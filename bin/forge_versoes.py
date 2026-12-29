"""Forge: o que `forge atualizar`, `forge voltar-versao` e o aviso de versão nova do doutor têm em comum (primeiro uso, F5).

Consulta as releases do Forge por `git` (grátis, R-CUSTO), com as mesmas defesas do `forge-check fontes` (docs/fontes-de-praticas.md):
só https, pasta corrente neutra (nunca o projeto), todos os outros protocolos negados, sem pergunta de senha, sem configuração
do git do usuário. Fixa e troca a versão do plugin pelo `claude plugin ...` (marketplace na tag `vX.Y.Z`, sempre no escopo do usuário). Só biblioteca padrão."""
import contextlib
import email.utils
import http.client
import ipaddress
import json
import os
import pwd
import re
import shutil
import signal
import ssl
import stat
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIMITE_CONSULTA = 15  # segundos para o `git ls-remote` e para o `git clone`
MARKETPLACE = "forge"
PLUGIN = "forge@forge"


DIGITOS = r"[0-9]{1,9}"  # só ASCII (`\d` casa U+0661) e com teto (o `int()` de 4300+ dígitos levanta ValueError)


def versao_de(texto):
    achou = re.fullmatch(rf"v?({DIGITOS})\.({DIGITOS})\.({DIGITOS})", str(texto).strip())
    return tuple(int(x) for x in achou.groups()) if achou else None


def versao_do_plugin():
    try:
        return json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("version", "")
    except (OSError, ValueError):
        return ""


def casa():
    return Path(os.environ.get("HOME") or Path.home())


def pasta_de_estado():
    return Path(os.environ.get("XDG_STATE_HOME") or casa() / ".local" / "state") / "forge"


# Endereço e consulta ---------------------------------------------------------------------------
def url_valida(url, permite_local=False):
    """Só `https://host/caminho`, sem usuário nem senha, sem espaço e sem começar com `-`. Local só nos testes."""
    if not isinstance(url, str) or not url or url != url.strip() or re.search(r"\s", url) or url.startswith("-"):
        return False
    if permite_local and url.startswith("/"):
        return True
    achou = re.fullmatch(r"https://([A-Za-z0-9.-]+)(:\d+)?(/[A-Za-z0-9._~/-]*)?", url)
    return bool(achou)


def permite_local():
    return os.environ.get("FORGE_PERMITE_LOCAL") == "1"  # só os testes


def url_do_forge():
    """O endereço do Forge publicado (`repository` do plugin.json), ou None se for inválido ou a consulta estiver desligada."""
    if os.environ.get("FORGE_VERIFICAR_VERSAO") == "0":
        return None
    try:
        padrao = json.loads((RAIZ / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("repository")
    except (OSError, ValueError):
        padrao = None
    url = os.environ.get("FORGE_REPO_URL") or padrao
    return url if url_valida(url, permite_local()) else None


def rodar_git(args, limite=LIMITE_CONSULTA):
    """`git` de rede com as defesas: protocolo só https, cwd vazio e neutro, sem pergunta, sem configuração do usuário."""
    local = permite_local()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_ALLOW_PROTOCOL="file" if local else "https", GIT_TERMINAL_PROMPT="0",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    protocolos = ["-c", "protocol.allow=never", "-c", "protocol.https.allow=always"]
    if local:
        protocolos += ["-c", "protocol.file.allow=always"]
    neutro = tempfile.mkdtemp(prefix="forge-neutro-")
    env["GIT_CEILING_DIRECTORIES"] = os.path.dirname(neutro)  # nenhum repositório acima da pasta neutra (TMPDIR dentro de um) vale
    try:
        r = subprocess.run(["git", *protocolos, "-c", f"core.hooksPath={os.devnull}", *args], cwd=neutro, env=env,
                           capture_output=True, text=True, timeout=limite)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired):
        return None, ""
    finally:
        shutil.rmtree(neutro, ignore_errors=True)


def ultima_versao(url, limite=LIMITE_CONSULTA):
    """(versão mais nova publicada como tag vX.Y.Z, erro). Sem conexão: (None, motivo); sem nenhuma tag: (None, None)."""
    codigo, saida = rodar_git(["ls-remote", "--tags", "--refs", "--", url, "refs/tags/v*"], limite)
    if codigo != 0:
        return None, "sem conexão com o endereço do Forge"
    return _maior_tag(saida), None


def _maior_tag(saida):
    """A maior versão entre as linhas `<sha>\trefs/tags/vX.Y.Z` de um `ls-remote`, ou None. A linha `^{}` e a marca não contam."""
    achadas = []
    for _, ref in _linhas_de_tag(saida):
        versao = versao_de(ref.removeprefix("refs/tags/"))
        if versao and ref.removeprefix("refs/tags/").startswith("v"):
            achadas.append(versao)
    if not achadas:
        return None
    return ".".join(str(n) for n in max(achadas))


LINHA_DE_TAG = re.compile(r"([0-9a-f]+)\t(refs/tags/[!-~]+)")  # sha e ref em ASCII visível, sem espaço


def _linhas_de_tag(saida):
    """Os pares (sha, ref) das linhas de um `ls-remote` que casam por inteiro. Só `\n` separa linha: o `splitlines()` cortaria
    em U+2028 e U+0085, que o git aceita em ref, e `sem-guarda/v0.50.1<U+2028>x` passaria por `sem-guarda/v0.50.1`."""
    for linha in saida.split("\n"):
        achou = LINHA_DE_TAG.fullmatch(linha)
        if achou:
            yield achou.groups()


# Marca de patch sem guarda (V1.1b a V1.1e): o `release.yml` cria a tag leve `sem-guarda/vX.Y.Z` no mesmo commit da `vX.Y.Z`.
NUMERO = r"(?:0|[1-9][0-9]{0,8})"  # o mesmo teto de DIGITOS
NOME_ESTRITO = rf"v{NUMERO}\.{NUMERO}\.{NUMERO}"
PREFIXO_MARCA = "refs/tags/sem-guarda/"


def patch_sem_guarda(url, atual, limite=LIMITE_CONSULTA, ultima_esperada=None):
    """(True, None) só se toda tag vX.Y.Z em (atual, ultima] tem a marca `refs/tags/sem-guarda/vX.Y.Z` de nome idêntico, as duas
    leves e no mesmo sha40, sem versão repetida; senão (False, erro ou None). Um único `ls-remote` dá a `ultima` (a mesma de
    `ultima_versao`) e as marcas. Intervalo vazio, saída vazia ou ilegível: (False, None); nunca exceção. Quem já tem a `ultima`
    de outra consulta a passa em `ultima_esperada`: se a desta saída for outra, (False, None) (V1.1d (c))."""
    if not url_valida(url, permite_local()):
        return False, "endereço do Forge inválido"
    de = versao_de(atual)
    if de is None:
        return False, "versão atual ilegível"
    codigo, saida = rodar_git(["ls-remote", "--tags", "--", url, "refs/tags/v*", PREFIXO_MARCA + "v*"], limite)
    if codigo != 0:
        return False, "sem conexão com o endereço do Forge"
    ultima = _maior_tag(saida)
    ate = versao_de(ultima)  # None sem tag: `versao_de(None)` não casa
    if ate is None or not de < ate:
        return False, None
    if ultima_esperada is not None and ultima != ultima_esperada:
        return False, None
    shas, anotadas, vezes = {}, set(), {}
    for sha, ref in _linhas_de_tag(saida):
        if ref.endswith("^{}"):
            anotadas.add(ref.removesuffix("^{}"))
            continue
        shas[ref] = sha
        nome = ref.removeprefix(PREFIXO_MARCA) if ref.startswith(PREFIXO_MARCA) else ref.removeprefix("refs/tags/")
        versao = versao_de(nome) if nome.startswith("v") else None
        if versao:
            chave = (ref.startswith(PREFIXO_MARCA), versao)
            vezes[chave] = vezes.get(chave, 0) + 1
    for (_, versao), n in vezes.items():
        if n > 1 and de < versao <= ate:
            return False, None  # V1.1b: a mesma versão em dois nomes (v0.50.2 e v0.50.02) ou a mesma ref duas vezes
    for ref, sha in shas.items():
        nome = ref.removeprefix("refs/tags/")
        versao = versao_de(nome) if nome.startswith("v") else None
        if versao is None or not de < versao <= ate:
            continue
        if not _marcada(ref, sha, shas, anotadas):
            return False, None
    return True, None


def _marcada(ref, sha, shas, anotadas):
    """A tag `ref` (refs/tags/vX.Y.Z) tem nome estrito, é leve, e a marca de nome idêntico existe, é leve e aponta o mesmo sha40."""
    nome = ref.removeprefix("refs/tags/")
    marca = PREFIXO_MARCA + nome
    if not re.fullmatch(NOME_ESTRITO, nome) or ref in anotadas or marca in anotadas:
        return False
    return re.fullmatch(r"[0-9a-f]{40}", sha) is not None and shas.get(marca) == sha


def baixar_tag(url, versao, destino):
    """Cópia rasa da tag v<versao> em `destino` (pasta nova). Devolve True se deu certo."""
    codigo, _ = rodar_git(["clone", "--quiet", "--depth", "1", "--branch", f"v{versao}", "--", url, str(destino)])
    return codigo == 0


def resumo_do_changelog(texto, depois_de, ate):
    """Uma linha por novidade das versões entre `depois_de` (exclusive) e `ate` (inclusive): o título em negrito e a primeira
    frase; marca as que pedem migração."""
    linhas, versao_atual = [], None
    for linha in texto.splitlines():
        cabecalho = re.match(r"## \[(\d+\.\d+\.\d+)\]", linha)
        if cabecalho:
            versao_atual = cabecalho.group(1)
            continue
        if linha.startswith("## "):
            versao_atual = None
        if not (versao_atual and linha.startswith("- ")):
            continue
        if not (versao_de(depois_de) < versao_de(versao_atual) <= versao_de(ate)):
            continue
        corpo = re.sub(r"`", "", linha[2:])
        corpo = re.sub(r"\*\*(.+?)\*\*", r"\1", corpo)
        frase = re.split(r"(?<=[.;])\s", corpo, maxsplit=1)[0]
        if len(frase) > 220:
            frase = frase[:217].rstrip() + "..."
        linhas.append(f"{versao_atual}: {frase}" + (" (precisa atualizar os arquivos do projeto)" if "requer migração" in corpo else ""))
    return linhas


# FORGE-SEMPRE-ATUAL (ADR 0017, RD10): a versão nova entra sozinha na abertura seguinte; o aviso não manda comando ao dono.
SUPERFICIES = {"projeto": "ela entra sozinha na próxima abertura do Jarvis sem trabalho em curso",
               "forge": "a cópia vigente avança sozinha na próxima abertura da sessão do Forge"}


def consultar_versao(limite):
    """A consulta às releases, com o resultado distinguível: {"estado", "atual", "ultima"}. `estado`: `desligada` (consulta desligada,
    endereço inválido ou versão local ilegível), `falhou` (sem conexão), `em_dia` ou `defasada` (há tag mais nova que o plugin)."""
    url, atual = url_do_forge(), versao_do_plugin()
    if url is None or versao_de(atual) is None:
        return {"estado": "desligada", "atual": atual, "ultima": ""}
    nova, erro = ultima_versao(url, limite)
    if erro:
        return {"estado": "falhou", "atual": atual, "ultima": ""}
    if nova is None or versao_de(nova) <= versao_de(atual):
        return {"estado": "em_dia", "atual": atual, "ultima": nova or ""}
    return {"estado": "defasada", "atual": atual, "ultima": nova}


def texto_de_versao_nova(atual, nova, superficie="projeto"):
    return f"Saiu a versão {nova} do Forge (você usa a {atual}); {SUPERFICIES[superficie]}. Nada a fazer."


def texto_de_versao_parada(causa, dias, carregada, main, extra="", superficie="projeto"):
    """Versão parada (v0478 E69.3, seção 4 do desenho aviso-versao-parada): a causa e o comando que a PESSOA roda, nunca
    "Nada a fazer". `extra`: a instalada (`sessao-antiga`), as vezes (`adiada`) ou a etapa (`falhou`)."""
    atalho, fora = ("jarvis-forge" if superficie == "forge" else "jarvis"), "num terminal fora do Claude: forge atualizar"
    inicio, onde = f"Forge parado há {dias} dias", f"na {carregada} (main na {main})"
    if causa == "sessao-antiga":
        return f"{inicio}: esta sessão usa a {carregada} e a instalada já é a {extra}. Para atualizar: digite /exit e rode {atalho} no terminal."
    if causa == "adiada":
        return (f"{inicio} {onde}: a atualização foi adiada {extra} vezes por trabalho em curso. Para atualizar: quando o trabalho "
                f"parar, digite /exit e rode {atalho}.")
    if causa == "falhou":
        return f"{inicio} {onde}: a atualização automática falhou ({extra}). Para atualizar, {fora}"
    return f"{inicio}: você usa a {carregada} e a main está na {main}. Para atualizar: feche esta sessão e abra pelo {atalho}; ou, {fora}"


def versao_instalada(casa_, projeto):
    """A maior versão do `forge@forge` no escopo do usuário ou no do `projeto` (installed_plugins.json, só leitura), ou None."""
    texto = _ler_limitado(Path(casa_) / ".claude" / "plugins" / "installed_plugins.json", LIMITE_INSTALADOS)
    try:
        entradas = json.loads(texto)["plugins"][PLUGIN]  # ausente: json.loads(None) levanta TypeError
    except (ValueError, TypeError, KeyError):
        return None
    versoes = [versao_de(e.get("version", "")) for e in (entradas if isinstance(entradas, list) else [])
               if isinstance(e, dict) and (e.get("scope") == "user" or e.get("projectPath") == str(projeto))]
    versoes = [v for v in versoes if v]
    return ".".join(map(str, max(versoes))) if versoes else None


def aviso_de_versao_nova(limite, superficie="projeto"):
    """Uma frase avisando que saiu versão nova do Forge, ou "" (em dia, sem rede, consulta desligada ou endereço inválido)."""
    r = consultar_versao(limite)
    return texto_de_versao_nova(r["atual"], r["ultima"], superficie) if r["estado"] == "defasada" else ""


# Relógio ----------------------------------------------------------------------------------------
LIMIAR_RELOGIO = 300  # segundos: abaixo disso a latência e a resolução de 1 s do `Date` explicam a diferença
TETO_RELOGIO = 30 * 24 * 3600  # acima disso o `Date` não é confiável: "não consegui conferir", não "relógio errado por 30 dias"


def host_publico(url):
    """O host de `https://host[:443]/...` se for nome público (com ponto, último rótulo com letra, nunca IP, `localhost` nem
    porta diferente de 443, sem usuário); senão None. Fecha a sondagem de rede interna por `FORGE_REPO_URL` (CR-2)."""
    achou = re.fullmatch(r"https://([A-Za-z0-9.-]+)(?::(\d+))?(?:/.*)?", url) if isinstance(url, str) else None
    if not achou or achou.group(2) not in (None, "443"):
        return None
    host = achou.group(1).lower()
    rotulos = host.split(".")
    if len(rotulos) < 2 or not all(rotulos) or host == "localhost" or rotulos[-1] == "localhost" \
            or not re.fullmatch(r"[a-z][a-z0-9-]*", rotulos[-1]):
        return None
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return host
    return None


def desvio_do_relogio(url, limite):
    """`hora remota - hora local`, em segundos, lida do cabeçalho `Date` do host de `url` (um `HEAD` em https, sem seguir redirecionamento,
    sem corpo, sem credencial, certificado validado, prazo TOTAL de `limite` s); None se não deu para conferir. Só informa: nunca acerta
    o relógio. `FORGE_RELOGIO_REMOTO=<época>` substitui a rede, só com FORGE_PERMITE_LOCAL=1 (os testes)."""
    if url is None or not url_valida(url, permite_local()):
        return None
    injetado = os.environ.get("FORGE_RELOGIO_REMOTO") if permite_local() else None
    if injetado:
        try:
            desvio = float(injetado) - time.time()
        except ValueError:
            return None
        return round(desvio) if abs(desvio) <= TETO_RELOGIO else None
    host = host_publico(url)
    if host is None:
        return None
    cabecalho = []

    def pedir():
        try:
            conexao = http.client.HTTPSConnection(host, 443, timeout=limite, context=ssl.create_default_context())
            conexao.request("HEAD", "/", headers={"User-Agent": "forge-doutor"})
            cabecalho.append(conexao.getresponse().getheader("Date"))
            conexao.close()
        except (OSError, http.client.HTTPException):
            pass

    fio = threading.Thread(target=pedir, daemon=True)
    fio.start()
    fio.join(limite)  # prazo total: conexão, resposta e leitura do cabeçalho
    if fio.is_alive() or not cabecalho or not isinstance(cabecalho[0], str) or len(cabecalho[0]) > 100:
        return None
    try:
        hora = email.utils.parsedate_to_datetime(cabecalho[0])
    except (ValueError, TypeError, IndexError, OverflowError):
        return None
    if hora.tzinfo is None:  # sem fuso explícito não há como comparar
        return None
    try:
        desvio = hora.timestamp() - time.time()
    except (ValueError, OverflowError, OSError):
        return None
    return round(desvio) if abs(desvio) <= TETO_RELOGIO else None


def texto_de_relogio(desvio):
    """A frase do aviso, ou "" (sem desvio medido ou dentro do limiar). O número é de minutos inteiros calculados aqui, nunca o texto do cabeçalho."""
    if desvio is None or abs(desvio) <= LIMIAR_RELOGIO:
        return ""
    estado = "atrasado" if desvio > 0 else "adiantado"
    return (f"O relógio deste computador está {round(abs(desvio) / 60)} min {estado} em relação ao GitHub: os horários dos registros "
            "e do quadro saem errados. Acerte o relógio do sistema (no WSL: `wsl --shutdown` no Windows e abra de novo).")


# Plugin ----------------------------------------------------------------------------------------
def claude(args, limite=180):
    """Roda o `claude` numa pasta neutra (nunca dentro do projeto): a troca do plugin não pode tocar nos arquivos dele.
    Numa sessão própria (`start_new_session`), para o Ctrl-C do terminal não o matar no meio da operação; se o Ctrl-C chegar aqui,
    espera o `claude` terminar e só então relança o `KeyboardInterrupt`."""
    interrompido = False
    try:
        with tempfile.TemporaryDirectory(prefix="forge-claude-") as neutro:
            p = subprocess.Popen(["claude", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 stdin=subprocess.DEVNULL, cwd=neutro, start_new_session=True)
            fim = time.monotonic() + limite
            while True:
                try:
                    saida, _ = p.communicate(timeout=max(fim - time.monotonic(), 0.1))
                    break
                except KeyboardInterrupt:
                    interrompido = True
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.communicate()
                    raise
    except (OSError, subprocess.TimeoutExpired) as erro:
        return 1, str(erro)
    if interrompido:
        raise KeyboardInterrupt
    return p.returncode, (saida or "").strip()


def tag_existe(url, versao):
    """A tag v<versao> existe no endereço do Forge (`ls-remote`, com as defesas). Sem conexão: False."""
    codigo, saida = rodar_git(["ls-remote", "--tags", "--refs", "--", url, f"refs/tags/v{versao}"])
    return codigo == 0 and saida.rstrip().endswith(f"refs/tags/v{versao}")


def fonte_para_add(origem):
    """O argumento do `claude plugin marketplace add` que recria a fonte `origem` (dicionário do settings ou da lista)."""
    if not isinstance(origem, dict):
        return None
    tipo = origem.get("source")
    if tipo in ("directory", "file") and isinstance(origem.get("path"), str):
        base = origem["path"]
    elif tipo == "github" and isinstance(origem.get("repo"), str):
        base = origem["repo"]
    elif tipo in ("git", "url") and isinstance(origem.get("url"), str):
        base = origem["url"]
    else:
        return None
    if not base or base.startswith("-") or re.search(r"\s", base):
        return None
    ref = origem.get("ref")
    return f"{base}#{ref}" if isinstance(ref, str) and ref and not ref.startswith("-") else base


def fonte_original():
    """A marketplace do Forge como está agora: {"fonte": argumento do `add`, "escopo": "user" (declarada no settings do usuário)
    ou "outro"}. None se não achar (lida do settings do usuário e, depois, de `claude plugin marketplace list --json`)."""
    try:
        dados = json.loads((casa() / ".claude" / "settings.json").read_text(encoding="utf-8"))
        fonte = fonte_para_add(dados["extraKnownMarketplaces"][MARKETPLACE]["source"])
    except (OSError, ValueError, KeyError, TypeError):
        fonte = None
    if fonte:
        return {"fonte": fonte, "escopo": "user"}
    codigo, saida = claude(["plugin", "marketplace", "list", "--json"], 60)
    try:
        lista = json.loads(saida) if codigo == 0 else []
    except ValueError:
        lista = []
    for item in lista if isinstance(lista, list) else []:
        if isinstance(item, dict) and item.get("name") == MARKETPLACE and fonte_para_add(item):
            return {"fonte": fonte_para_add(item), "escopo": "outro"}
    return None


def instalar_plugin():
    codigo, saida = claude(["plugin", "update", PLUGIN, "--scope", "user"])
    if codigo != 0:
        codigo, saida = claude(["plugin", "install", PLUGIN, "--scope", "user"])
    return codigo == 0, saida


def trocar_marketplace(fonte):
    """Troca a marketplace do usuário por `fonte` e deixa o plugin instalado. (deu certo, saída). Nunca `marketplace remove`: ele
    desinstala o plugin do usuário e dos projetos e apaga o `enabledPlugins` do `.claude/settings.json` versionado (FORGE-SEMPRE-ATUAL,
    prova U3); o `add <url>#<tag> --scope user` sobre a marketplace existente sobe e desce a versão (prova U2) e mantém os projetos."""
    codigo, saida = claude(["plugin", "marketplace", "add", fonte, "--scope", "user"])
    if codigo != 0:
        return False, saida
    return instalar_plugin()


def arquivo_da_fonte_original():
    return pasta_de_estado() / "marketplace-original.json"


def gravar_fonte_original(original):
    """Guarda a fonte e o escopo da marketplace ANTES de qualquer remoção (permissão 600): é daqui que `forge voltar-versao` recupera
    a marketplace se a troca for interrompida. Falha de gravação não impede a troca (a recuperação cai nos comandos manuais)."""
    arquivo = arquivo_da_fonte_original()
    try:
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        temporario = arquivo.with_name(arquivo.name + ".tmp")
        descritor = os.open(temporario, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(descritor, "w", encoding="utf-8") as saida:
            saida.write(json.dumps({"fonte": original["fonte"], "escopo": original["escopo"]}, ensure_ascii=False, indent=2) + "\n")
        os.replace(temporario, arquivo)
        arquivo.chmod(0o600)
    except OSError:
        pass


def fonte_original_gravada():
    """A fonte guardada por `gravar_fonte_original`, ou None (sem arquivo ou conteúdo inválido)."""
    try:
        dados = json.loads(arquivo_da_fonte_original().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(dados, dict) and isinstance(dados.get("fonte"), str) and dados.get("escopo") in ("user", "outro") \
            and fonte_para_add({"source": "url", "url": dados["fonte"]}):
        return {"fonte": dados["fonte"], "escopo": dados["escopo"]}
    return None


def comandos_manuais(fonte):
    return (f"`claude plugin marketplace add {fonte} --scope user` e `claude plugin install {PLUGIN} --scope user` "
            f"(ou `claude plugin update {PLUGIN} --scope user`)")


def devolver_original(original):
    """Readiciona a fonte de antes por `add` sobre a existente (nunca `remove`, que desinstalaria os projetos). Escopo "outro": a fonte
    de antes vinha de fora do settings do usuário; o `add` a declara também no escopo do usuário, que é o que o `forge atualizar` usa."""
    return trocar_marketplace(original["fonte"])[0]


def git(projeto, *args):
    """(código, saída sem espaços nas pontas) do `git -C projeto ...`; usado por `forge atualizar` e `forge voltar-versao` (FILA-31 F3).
    Nem a troca de branch nem a busca descem ao repositório aninhado, mesmo que a config do usuário mande (v049 E1.3707)."""
    r = subprocess.run(["git", "-C", str(projeto), *SEM_FSMONITOR, "-c", "submodule.recurse=false", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


SEM_FSMONITOR = ("-c", "core.fsmonitor=")  # v049 E1.3677: ler o estado do projeto não roda programa dele
VAZIO = "FORGE_VERSOES_VAZIO"  # variável vazia do `--config-env`, que aceita nome de filtro com `=`


class EstadoIlegivel(Exception):
    """O git não conseguiu ler o estado: quem chama não pode dar a árvore por limpa."""


def _comando_neutro(pasta):
    """(comando, ambiente) do git em `pasta`: sem fsmonitor, trava opcional, busca de objeto nem variável que aponte outro repositório
    (as `GIT_CONFIG_*` ficam), e com os filtros e eventos de gancho da config do repositório vazios. Os do usuário ficam: sem o
    filtro dele, o arquivo guardado por filtro pareceria alterado. Extensão do git-lfs na config do repositório é `EstadoIlegivel`: o
    filtro do usuário obedeceria a ela (v049 E1.3708). Em bytes e com `LC_ALL=C`: o nome pode não ser UTF-8."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k.startswith("GIT_CONFIG_")}
    env.update({VAZIO: "", "GIT_ALLOW_PROTOCOL": "none", "GIT_NO_LAZY_FETCH": "1"})
    cmd = ["git", "--no-optional-locks", *SEM_FSMONITOR, "-C", str(pasta)]
    r = subprocess.run([*cmd, "config", "-z", "--show-scope", "--name-only", "--get-regexp", "^(filter[.]|lfs[.]|hook[.].*[.]event$)"],
                       env={**env, "LC_ALL": "C"}, capture_output=True)
    if r.returncode not in (0, 1):  # 1 é "nenhuma chave"; negativo, morto por sinal
        raise EstadoIlegivel(r.stderr.decode("utf-8", "backslashreplace").strip())
    campos = r.stdout.split(b"\0")
    chaves = [chave for escopo, chave in zip(campos[::2], campos[1::2]) if escopo in (b"local", b"worktree")]
    if any(chave.lower().startswith(b"lfs.extension.") for chave in chaves):
        raise EstadoIlegivel(f"a config de {pasta} define extensão de filtro do git-lfs")
    return cmd + [b"--config-env=" + chave + b"=" + VAZIO.encode() for chave in chaves if not chave.startswith(b"lfs.")], env


def _git_neutro(pasta, *args, aceita=(0,), entrada=None):
    """O stdout, em bytes, do git que não roda programa do repositório; código fora de `aceita` é `EstadoIlegivel`."""
    cmd, env = _comando_neutro(pasta)
    r = subprocess.run([*cmd, *args], env=env, capture_output=True, input=entrada)
    if r.returncode not in aceita:
        raise EstadoIlegivel(r.stderr.decode("utf-8", "backslashreplace").strip())
    return r.stdout


def aninhados(topo):
    """Os caminhos, em bytes e na ordem do índice, dos repositórios aninhados que o índice registra."""
    indice = _git_neutro(topo, "ls-files", "--stage", "-z").split(b"\0")
    return dict.fromkeys(item.partition(b"\t")[2] for item in indice if item.startswith(b"160000 "))


def _ignore_dos_submodulos(topo):
    """(padrão, {caminho: valor}) do `ignore` que o git usaria: `.gitmodules`, vencido pela config, e `diff.ignoreSubmodules`."""
    dados = {}
    for origem in (("--file", ".gitmodules"), ()):
        lido = _git_neutro(topo, "config", "-z", *origem, "--get-regexp",
                           "^(submodule[.].*[.](path|ignore)|diff[.]ignoresubmodules)$", aceita=(0, 1))
        for chave, _, valor in (item.partition(b"\n") for item in lido.split(b"\0") if item):
            nome, _, campo = chave.rpartition(b".")
            dados.setdefault(nome, {})[campo] = valor
    return dados.get(b"diff", {}).get(b"ignoresubmodules", b"none"), {d[b"path"]: d[b"ignore"] for d in dados.values() if b"path" in d and b"ignore" in d}


# Uma entrada do `git ls-files --debug -z`; se o formato mudar, nada casa e o arquivo segue como mudado
DADOS_NO_INDICE = re.compile(rb"([^\0]+)\0  ctime: (\d+):(\d+)\n  mtime: (\d+):(\d+)\n  dev: \d+\tino: (\d+)\n"
                             rb"  uid: \d+\tgid: \d+\n  size: (\d+)\tflags: [0-9a-f]+\n")


def _filtrados(topo, nomes):
    """Dos `nomes`, os que passam por filtro da config do repositório."""
    prefixo = b"--config-env=filter."
    filtros = {o[len(prefixo):].rpartition(b"=")[0].rpartition(b".")[0] for o in _comando_neutro(os.fsdecode(topo))[0]
               if os.fsencode(o).startswith(prefixo)}
    campos = _git_neutro(os.fsdecode(topo), "check-attr", "-z", "--stdin", "filter", entrada=b"\0".join(nomes) + b"\0").split(b"\0")
    return {nome for nome, filtro in zip(campos[::3], campos[2::3]) if filtro in filtros}


def _intactos_no_indice(topo, nomes):
    """Dos `nomes`, os que passam por filtro da config do repositório e seguem como o git os gravou: horários (no nanossegundo), inode
    e tamanho iguais aos do índice. O git compara só os segundos e, na dúvida, relê o conteúdo; sem o filtro, que aqui não roda, o
    arquivo limpo pareceria mudado (v052 E900.276). Só a data mudada não entra: sem o filtro, é igual a uma troca do mesmo tamanho."""
    if not nomes:
        return set()
    filtrados = _filtrados(topo, nomes)
    intactos = set()
    for nome, *dados in DADOS_NO_INDICE.findall(_git_neutro(os.fsdecode(topo), "ls-files", "--debug", "-z")):
        if nome not in filtrados:
            continue
        try:
            real = os.lstat(os.path.join(topo, nome))
        except OSError:  # sumiu depois da leitura: segue como mudado
            continue
        # o índice guarda o inode e o tamanho em 32 bits
        if [int(d) for d in dados] == [*divmod(real.st_ctime_ns, 10**9), *divmod(real.st_mtime_ns, 10**9),
                                       real.st_ino & 0xFFFFFFFF, real.st_size & 0xFFFFFFFF]:
            intactos.add(nome)
    return intactos


def pode_ser_so_a_data(projeto):
    """Tudo o que o `estado` dá por mudado passa por filtro do projeto e segue com o tamanho e o modo do índice: sem rodar o filtro,
    não se sabe se mudou mais que a data (v052 E900.288). Qualquer outra mudança, ou leitura que falhe, é False."""
    try:
        topo = _git_neutro(projeto, "rev-parse", "--show-toplevel").rstrip(b"\n")
        achados = estado(projeto, "-unormal")
        nomes = [nome for coluna, nome in achados if coluna == " M"]
        if len(nomes) != len(achados) or set(nomes) - _filtrados(topo, nomes):
            return False
        indice = _git_neutro(os.fsdecode(topo), "ls-files", "--stage", "-z").split(b"\0")
        modos = {nome: dados.split()[0] for dados, _, nome in (item.partition(b"\t") for item in indice if item)}
        tamanhos = {nome: int(dados[-1]) for nome, *dados in
                    DADOS_NO_INDICE.findall(_git_neutro(os.fsdecode(topo), "ls-files", "--debug", "-z"))}
        for nome in nomes:
            real = os.lstat(os.path.join(topo, nome))
            modo = b"100755" if real.st_mode & stat.S_IXUSR else b"100644"
            if modos.get(nome) != modo or tamanhos.get(nome) != real.st_size & 0xFFFFFFFF:
                return False
    except (EstadoIlegivel, OSError):
        return False
    return True


def estado(projeto, *opcoes):
    """[(coluna, nome em bytes)] do `git status --porcelain` com `opcoes`, sem rodar programa da config do repositório nem de
    submódulo dele; o renomeado sai pelo nome novo. O git não entra nos submódulos (lá valeria a config deles): cada um é lido
    aqui, com a mesma proteção, e o sujo sai como ` M`, respeitado o `ignore` do usuário. `EstadoIlegivel` se algo não pôde ser lido.
    O arquivo guardado por filtro do projeto e que ninguém tocou não conta como mudado (`_intactos_no_indice`)."""
    topo = _git_neutro(projeto, "rev-parse", "--show-toplevel").rstrip(b"\n")
    entradas = iter(_git_neutro(projeto, "status", "--porcelain", "-z", "--ignore-submodules=dirty", *opcoes).split(b"\0"))
    achados = []
    for entrada in entradas:
        if not entrada:
            continue
        achados.append((entrada[:2].decode("ascii"), entrada[3:]))
        if {"R", "C"} & set(achados[-1][0]):
            next(entradas, None)  # com -z, o nome de origem do renomeado ou copiado vem na entrada seguinte
    submodulos = aninhados(os.fsdecode(topo))
    intactos = _intactos_no_indice(topo, [nome for col, nome in achados if col == " M" and nome not in submodulos])
    achados = [(col, nome) for col, nome in achados if nome not in intactos]
    padrao, ignore = _ignore_dos_submodulos(os.fsdecode(topo))
    vistos = {nome for _, nome in achados}
    achados = [(col, nome) for col, nome in achados if not (col == " M" and nome in submodulos and ignore.get(nome, padrao) == b"all")]
    for nome in submodulos:
        pasta, regra = os.path.join(topo, nome), ignore.get(nome, padrao)
        if nome in vistos or regra in (b"all", b"dirty") or not os.path.lexists(os.path.join(pasta, b".git")):
            continue
        if _estado_do_submodulo(topo, nome, *(("-uno",) if regra == b"untracked" else opcoes)):
            achados.append((" M", nome))
    return achados


def _estado_do_submodulo(topo, nome, *opcoes):
    """O `estado` de dentro do submódulo; `EstadoIlegivel` se a pasta dele não for a raiz do repositório que responde."""
    pasta = os.path.join(topo, nome)
    if _git_neutro(os.fsdecode(pasta), "rev-parse", "--show-toplevel").rstrip(b"\n") != pasta:
        raise EstadoIlegivel(f"o submódulo {nome.decode('utf-8', 'backslashreplace')} aponta para outra pasta")
    return estado(os.fsdecode(pasta), *opcoes)


def nao_salvas_alem_do_commit_de_submodulo(topo):
    """O que há por salvar no projeto, menos o submódulo registrado que só está em outro commit (v049 E1.3935). Lido pelo `estado`,
    como no `forge-upgrade`: nenhum programa da config do projeto roda, nem o filtro (v052 E900.290)."""
    registrados = aninhados(topo)
    return [nome for col, nome in estado(topo, "-unormal")
            if col != " M" or nome not in registrados or _estado_do_submodulo(os.fsencode(topo), nome, "-unormal")]


def arquivos_alterados(projeto):
    """Os arquivos versionados com mudança (sem os não versionados). Conjunto vazio se `projeto` é None; None se o git não leu."""
    if projeto is None:
        return set()
    try:
        return {os.fsdecode(nome) for _, nome in estado(projeto, "-uno")}
    except EstadoIlegivel:
        return None


def restaurar_projeto(projeto, antes):
    """Defesa extra: devolve (`git checkout -- <arquivo>`) só o que estava limpo em `antes` (a foto de `arquivos_alterados` tirada antes
    da troca) e ficou alterado depois. Nunca toca em arquivo que já estava alterado. Diz quais arquivos e por quê. "" se nada (o texto começa com ". " e não termina com ponto)."""
    if projeto is None:
        return ""
    depois = arquivos_alterados(projeto)
    if antes is None or depois is None:
        return ". Não consegui conferir se a troca do plugin mudou algum arquivo do projeto (o git não leu o estado); confira com git status"
    sujou = sorted(depois - antes)
    if not sujou:
        return ""
    nomes = ", ".join(os.fsencode(a).decode("utf-8", "backslashreplace") for a in sujou)
    cmd, env = _comando_neutro(projeto)
    for arquivo in [] if any(os.fsencode(o).startswith(b"--config-env=filter.") for o in cmd) else sujou:  # sem o filtro, sairia errado
        subprocess.run([*cmd, "-c", "core.hooksPath=/dev/null", "--literal-pathspecs", "checkout", "--no-recurse-submodules", "--", arquivo],
                       env=env, capture_output=True)
    resto = arquivos_alterados(projeto)
    if resto is None or resto & set(sujou):
        return f". Mudou na troca do plugin: {nomes}. Não restaurei tudo (filtro do projeto, submódulo ou falha do git); confira com git status"
    return (f". Restaurei {nomes}: o arquivo estava salvo, mudou durante a troca do plugin e não era uma mudança sua, "
            f"então o devolvi ao que estava salvo")


@contextlib.contextmanager
def _sigterm_como_interrupcao():
    """Durante o trecho crítico, SIGTERM vira `KeyboardInterrupt` (para a marketplace original ser devolvida)."""
    def tratar(_numero, _quadro):
        raise KeyboardInterrupt
    try:
        anterior = signal.signal(signal.SIGTERM, tratar)
    except ValueError:  # fora da thread principal
        yield
        return
    try:
        yield
    finally:
        signal.signal(signal.SIGTERM, anterior)


@contextlib.contextmanager
def _sem_interrupcao():
    """Enquanto devolve a marketplace, ignora Ctrl-C e SIGTERM: a recuperação não pode ser cortada."""
    try:
        antigos = [signal.signal(n, signal.SIG_IGN) for n in (signal.SIGINT, signal.SIGTERM)]
    except ValueError:
        yield
        return
    try:
        yield
    finally:
        signal.signal(signal.SIGINT, antigos[0])
        signal.signal(signal.SIGTERM, antigos[1])


def fixar_plugin(url, versao, voltar_para=None, projeto=None):
    """Deixa o plugin do Forge fixado na tag v<versao>, só no escopo do usuário (`--scope user`): marketplace readicionada com
    `<endereço>#v<versao>` e plugin atualizado (ou instalado). Antes de qualquer remoção confirma a tag e guarda a fonte e o escopo
    originais; se algo falhar, readiciona exatamente a fonte original. Depois devolve só o que a troca alterou em arquivo versionado do `projeto` (nunca o que já estava alterado).
    Devolve (deu certo, mensagem em linguagem simples)."""
    antes = arquivos_alterados(projeto)
    if not tag_existe(url, versao):
        return False, f"não consegui confirmar a versão {versao} no endereço do Forge (sem conexão ou ela não existe). Não mexi no plugin"
    original = fonte_original()
    if original is None:
        original = fonte_original_gravada()
        if original is None:
            return False, ("não achei a marketplace do Forge no seu Claude (ela tem de estar instalada pelo endereço do Forge). "
                           f"Não mexi no plugin. Para instalar à mão: {comandos_manuais(url)}")
        if not devolver_original(original):
            return False, ("a marketplace do Forge sumiu do seu Claude e não consegui readicioná-la pela fonte guardada. "
                           f"Para refazer à mão: {comandos_manuais(original['fonte'])}")
    else:
        gravar_fonte_original(original)
    try:
        with _sigterm_como_interrupcao():
            deu, saida = trocar_marketplace(f"{url}#v{versao}")
    except KeyboardInterrupt:
        with _sem_interrupcao():
            devolveu = devolver_original(original)
        print("\nForge: interrompido durante a troca do plugin. " + (
            f"Devolvi a marketplace como estava ({original['fonte']})." if devolveu else
            f"Não consegui devolver a marketplace. Para refazer à mão: {comandos_manuais(original['fonte'])}"), file=sys.stderr)
        raise
    if deu:
        return True, f"o plugin do Forge está fixado na versão {versao}" + restaurar_projeto(projeto, antes)
    devolveu = devolver_original(original)
    aviso = restaurar_projeto(projeto, antes)
    como = f"Para refazer à mão: {comandos_manuais(original['fonte'])}"
    if devolveu:
        return False, (f"não consegui trocar o plugin para a versão {versao} ({saida[:160]}); devolvi a marketplace como estava "
                       f"({original['fonte']}, escopo {original['escopo']}){aviso}")
    return False, f"não consegui trocar o plugin para a versão {versao} ({saida[:160]}) nem devolver o de antes. {como}{aviso or '.'}"


def problemas_do_doutor(pasta_bin, projeto):
    """(lista de problemas, saída) do `forge-doutor --rapido` que está em `pasta_bin`. Sem problema: ([], "")."""
    try:
        r = subprocess.run([str(Path(pasta_bin) / "forge-doutor"), "--rapido", str(projeto)], capture_output=True, text=True,
                           stdin=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as erro:
        return [f"o doutor não rodou ({erro})"], ""
    if r.returncode == 0:
        return [], ""
    saida = (r.stdout + r.stderr).strip()
    return [l[2:].strip() for l in saida.splitlines() if l.startswith("- ")] or [saida or "o doutor terminou com erro"], saida


# Terminal --------------------------------------------------------------------------------------
def tem_terminal():
    return sys.stdin.isatty() and sys.stdout.isatty()


VARIAVEIS_DO_CLAUDE_CODE = ("CLAUDECODE", "CLAUDE_CODE_ENTRYPOINT")  # o Claude Code define as duas nos processos que roda


def _pai_e_nome(pid):
    """(pid do pai, nome do processo) lidos de /proc/<pid>/stat; (0, "") se não der para ler."""
    try:
        stat = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8", errors="replace")
        return int(stat[stat.rfind(")") + 2:].split()[1]), stat[stat.find("(") + 1:stat.rfind(")")]
    except (OSError, ValueError, IndexError):
        return 0, ""


def motivo_dentro_do_claude():
    """O que mostra que este processo roda dentro do Claude: "ambiente", "claude" ou "bwrap"; "" fora dele. A subida começa
    no pai lido em /proc/self/stat, no namespace de pid do próprio /proc: no sandbox do Bash o /proc pode ser de outro
    namespace (o `getppid` dá um pid que lá não existe, e o pid 1 visível não é o bwrap), e só essa subida acha o bwrap."""
    if any(os.environ.get(v) for v in VARIAVEIS_DO_CLAUDE_CODE):
        return "ambiente"
    pid, vistos = _pai_e_nome("self")[0] or os.getppid(), set()
    while pid > 1 and pid not in vistos:
        vistos.add(pid)
        pai, nome = _pai_e_nome(pid)
        if nome.lower() in ("claude", "claude.exe"):
            return "claude"
        if nome.lower() == "bwrap":
            return "bwrap"
        pid = pai
    return "bwrap" if _pai_e_nome(1)[1].lower() == "bwrap" else ""


def dentro_do_claude():
    """True se este processo foi chamado de dentro de uma sessão do Claude Code (um agente): variável do Claude Code no ambiente
    ou um processo ancestral chamado `claude`. Vale mesmo com pty, `$(...)` ou `bash <<<`, que escapam do hook `conformidade`.
    No sandbox do Bash o `claude` fica fora do namespace e o pid 1 visível é o `bwrap`: ancestral `bwrap` e o pid 1 `bwrap`
    (lido à parte: lá o `/proc` de um pai pode não abrir e cortar a subida) também contam como dentro (falha para o lado
    seguro). É dissuasão, não fronteira: fora do sandbox, um processo órfão perde a ascendência."""
    return bool(motivo_dentro_do_claude())


def aviso_do_flatpak():
    """A saída do dono num terminal Flatpak, que roda no bwrap como o sandbox do Claude: dita só quando o bwrap decidiu."""
    if motivo_dentro_do_claude() == "bwrap":
        return (" Se este já é o seu terminal e ele é de um app Flatpak (lá o bwrap também está acima do terminal, e não dá "
                "para distingui-lo do sandbox do Claude), abra um terminal do sistema, fora do Flatpak, e rode de novo.")
    return ""


def recusar_dentro_do_claude(comando):
    """Mensagem (para stderr) se `comando` foi chamado de dentro do Claude; None se pode seguir."""
    if dentro_do_claude():
        return (f"{comando}: isto é com você, não com o Claude. Rode no seu terminal, fora do Claude (a atualização muda o "
                f"seu Forge e pede a sua confirmação). Não mudei nada.{aviso_do_flatpak()}")
    return None


def confirmar(pergunta):
    """True só com s ou sim; Enter, outra coisa ou fim da entrada contam como não."""
    try:
        resposta = input(f"{pergunta} [s/N] ")
    except EOFError:
        return False
    return resposta.strip().lower() in ("s", "sim")


# Hooks do modelo que o hook do projeto não chama (Q2, E6.10) ----------------------------------
SHELLS = ("sh", "bash", "dash")


def _shell_do_hook(texto):
    """True se a primeira linha é a de um hook de shell (`#!/bin/sh`, `#!/usr/bin/env bash`...)."""
    primeira = texto.split("\n", 1)[0].strip()
    if not primeira.startswith("#!"):
        return False
    partes = primeira[2:].split()
    if partes and partes[0].endswith("/env"):
        partes = partes[1:]
    return bool(partes) and Path(partes[0]).name in SHELLS


def hooks_sem_chamada(projeto, modelo):
    """Os `<hook>.local` que o modelo (`templates/projeto/` da versão) entrega, que o projeto TEM e que o `<hook>` do projeto não
    chama. Devolve [(hook, local, motivo)], motivo em `sem-hook` (o projeto não tem o `<hook>`), `nao-chama` (o `<hook>` não cita o
    `.local`) ou `sem-exec` (o `.local` não é executável: o modelo só o roda se for). Só lê; nunca muda nada."""
    achados = []
    pasta_modelo, pasta = Path(modelo) / ".githooks", Path(projeto) / ".githooks"
    if not pasta_modelo.is_dir():
        return achados
    for entrada in sorted(pasta_modelo.iterdir()):
        if not entrada.name.endswith(".local") or len(entrada.name) <= 6:
            continue
        hook, local = entrada.name[:-6], pasta / entrada.name
        if not local.is_file():
            continue
        alvo = pasta / hook
        if not alvo.is_file():
            achados.append((hook, entrada.name, "sem-hook"))
            continue
        try:
            texto = alvo.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if entrada.name not in texto:
            achados.append((hook, entrada.name, "nao-chama"))
        elif not os.access(local, os.X_OK):
            achados.append((hook, entrada.name, "sem-exec"))
    return achados


def ligar_hook(projeto, hook, local):
    """Liga a chamada: põe, logo depois do `#!` do `<hook>` do projeto (shell, sem fim de linha do Windows), duas linhas que rodam o
    `<local>` (o stdin do git não é entregue a ele). Nada é apagado nem reescrito; falha de qualquer tipo não muda o arquivo.
    Devolve True se ligou."""
    alvo = Path(projeto) / ".githooks" / hook
    try:
        texto = alvo.read_bytes().decode("utf-8")  # bytes: read_text trocaria o fim de linha do Windows e o `\r` sumiria
    except (OSError, UnicodeDecodeError):
        return False
    if "\r" in texto or alvo.is_symlink() or not _shell_do_hook(texto):
        return False
    primeira, _, resto = texto.partition("\n")
    chamada = (f"# Forge: roda o {local} que o modelo entrega (ligado pelo forge atualizar; o projeto o ajusta)\n"
               f'if [ -x "$(dirname "$0")/{local}" ]; then "$(dirname "$0")/{local}" "$@" </dev/null || exit 1; fi\n')
    try:
        alvo.write_bytes((primeira + "\n" + chamada + resto).encode("utf-8"))
    except OSError:
        return False
    return True


def texto_do_hook_sem_chamada(hook, local, motivo, ligou=False):
    """A frase para o dono, em linguagem simples."""
    if ligou:
        return (f"O arquivo .githooks/{local} que o Forge entrega não era chamado pelo .githooks/{hook} do projeto. Liguei a chamada "
                f"(duas linhas no começo de .githooks/{hook}, nada apagado) e deixei num commit à parte; confira no pull request.")
    if motivo == "sem-exec":
        return f"O .githooks/{local} existe, mas não é executável, então o .githooks/{hook} não o roda. Para ligar: chmod +x .githooks/{local}"
    if motivo == "sem-hook":
        return (f"O projeto tem o .githooks/{local}, mas não tem o .githooks/{hook}, então ninguém o chama e a checagem não roda. "
                f"Copie o .githooks/{hook} do modelo do Forge (templates/projeto/.githooks/{hook}) ou peça ao Jarvis.")
    return (f"O .githooks/{local} que o Forge entrega não é chamado pelo .githooks/{hook} do projeto, então a checagem não roda. "
            f"Não mexi no seu hook (não é um script de shell simples). Peça ao Jarvis para chamar o {local} dentro do {hook}, "
            f"ou copie o {hook} do modelo (templates/projeto/.githooks/{hook}).")


# Ponto de retorno ------------------------------------------------------------------------------
def pasta_de_retornos(projeto):
    return pasta_de_estado() / "retorno" / projeto.name


def arquivos_versionados(projeto, pasta):
    """Os arquivos que o git do projeto versiona em `pasta` (caminhos relativos ao projeto)."""
    r = subprocess.run(["git", "-C", str(projeto), "ls-files", "-z", "--", pasta], capture_output=True, text=True)
    return [a for a in r.stdout.split("\0") if a]


def criar_ponto(projeto, meta):
    """Guarda só os arquivos VERSIONADOS de `.forge/` e o `meta.json` (versão do plugin e o resto da volta). Nada que não esteja
    no git: `settings.local.json`, chaves e arquivos locais ficam de fora. A pasta é só do dono (700). Devolve a pasta do ponto."""
    base = pasta_de_retornos(projeto)
    base.mkdir(parents=True, exist_ok=True)
    ponto = base / (time.strftime("%Y%m%d-%H%M%S-") + f"{time.time_ns() % 1_000_000:06d}")
    ponto.mkdir(parents=True)
    for pasta in (ponto, base, pasta_de_estado() / "retorno", pasta_de_estado()):
        pasta.chmod(0o700)
    for arquivo in arquivos_versionados(projeto, ".forge"):
        origem = projeto / arquivo
        if origem.is_file():
            destino = ponto / "forge" / Path(arquivo).relative_to(".forge")
            destino.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origem, destino)
    (ponto / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with open(pasta_de_estado() / "versoes.log", "a", encoding="utf-8") as log:
        log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{projeto.name}\t{meta['plugin_antes']}\t{meta['plugin_depois']}\n")
    return ponto


def ultimo_ponto(projeto):
    """(pasta, meta) do ponto de retorno mais recente DESTE projeto ainda não usado, ou (None, None)."""
    pasta = pasta_de_retornos(projeto)
    for ponto in sorted(pasta.iterdir(), reverse=True) if pasta.is_dir() else []:
        try:
            meta = json.loads((ponto / "meta.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(meta, dict) and not meta.get("usado") and meta.get("projeto") == str(projeto):
            return ponto, meta
    return None, None


def marcar_usado(ponto, meta):
    meta["usado"] = True
    (ponto / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# Cache do plugin (M11) -------------------------------------------------------------------------
# ~/.claude/plugins/cache/<marketplace>/forge/<X.Y.Z>/ guarda cada versão já instalada, e o Claude Code não poda. Só sai a
# pasta que é do Forge pela forma (CM-1 a CM-3), está fora de todo `installPath` (CM-5), não é a carregada (CM-4) nem uma das
# duas maiores (CM-13), sem atalho no caminho (CM-2) e no mesmo disco (CM-8). Na dúvida, nada sai.
LIMITE_PLUGIN_JSON = 64 * 1024
LIMITE_INSTALADOS = 1024 * 1024
MANTER_MAIORES = 2


def _versao_estrita(nome):
    achou = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", nome)
    return tuple(int(x) for x in achou.groups()) if achou else None


def raiz_do_cache(casa_):
    """O caminho real de <casa>/.claude/plugins/cache, ou None se não é pasta, é atalho, é `/` ou é a própria casa (CM-6)."""
    cache = Path(casa_) / ".claude" / "plugins" / "cache"
    try:
        if cache.is_symlink() or not cache.is_dir():
            return None
        real = cache.resolve(strict=True)
    except OSError:
        return None
    if real == Path("/") or real == Path(casa_).resolve():
        return None
    return real


def _ler_limitado(caminho, limite):
    """O texto de um arquivo regular de até `limite` bytes (sem seguir atalho), ou None."""
    try:
        fd = os.open(caminho, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
    except OSError:
        return None
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            return None
        with os.fdopen(fd, "rb", closefd=False) as arq:
            bruto = arq.read(limite + 1)
        return bruto.decode("utf-8") if len(bruto) <= limite else None
    except (OSError, UnicodeDecodeError):
        return None
    finally:
        os.close(fd)


# Prova de atraso da máquina (VD3-GUARDA-SEM-PROVA-FORA-DE-WT) ------------------------------------
PROVA_DA_MAQUINA = "versao-nova.json"  # em `~/.forge/maquina`, gravada pelo hook doutor: uma entrada por versão do plugin atrasada
LIMITE_PROVA = 64 * 1024  # o mesmo teto do `_maquina.ler`


def _provas_da_maquina():
    """O objeto do arquivo; {} só se ele ou a pasta não existe. O que existe e não se lê levanta. A casa é a do usuário do processo
    (`pwd`), nunca `HOME` nem `FORGE_MAQUINA`, que quem chama a guarda pode trocar (S6)."""
    pasta = Path(pwd.getpwuid(os.getuid()).pw_dir) / ".forge" / "maquina"
    try:
        if stat.S_ISLNK(os.lstat(pasta).st_mode):  # antes de procurar o arquivo: o link para uma pasta vazia não é ausência
            raise ValueError("a pasta da máquina é link")
        os.lstat(pasta / PROVA_DA_MAQUINA)
    except FileNotFoundError:  # só este erro é ausência: laço de link ou permissão negada não prova que o arquivo falta (S8)
        return {}
    provas = json.loads(_ler_limitado(pasta / PROVA_DA_MAQUINA, LIMITE_PROVA))  # None (ilegível) levanta TypeError
    if not isinstance(provas, dict):
        raise ValueError("a prova da máquina não é um objeto")
    return provas


def prova_da_maquina(minha):
    """("correcao" | "atrasada" | "erro", texto) da prova que o doutor guardou para a versão `minha` do plugin, com os textos do
    `ler_o_cache` do forge-check; None sem prova desta versão. Nunca `ok`: a prova da máquina só agrava o resultado de quem chama."""
    try:
        provas = _provas_da_maquina()
        if minha not in provas:
            return None
        prova = provas[minha]
        atual, ultima = versao_de(prova["atual"]), versao_de(prova["ultima"])
        if prova["defasado"] is not True or prova["atual"] != minha or atual >= ultima:
            raise ValueError("entrada fora da forma")
    except Exception:  # noqa: BLE001 - JSON aninhado demais, número enorme, chave ou tipo errado: nada disso prova que está em dia
        return "erro", f"a prova de versão em ~/.forge/maquina/{PROVA_DA_MAQUINA} está ilegível"
    if atual[:2] == ultima[:2] and ultima[2] - atual[2] == 1:
        return "correcao", f"{minha} uma versão de correção atrás de {'.'.join(map(str, ultima))}"
    return "atrasada", minha


def pasta_do_forge_valida(pasta, raiz):
    """True se `pasta` é <raiz>/<mkt>/forge/<X.Y.Z> sem atalho no caminho, no disco da raiz, com plugin.json do Forge na versão do nome."""
    try:
        rel = pasta.relative_to(raiz)
    except ValueError:
        return False
    partes = rel.parts
    if len(partes) != 3 or partes[1] != "forge" or partes[0] in ("", ".", "..") or not _versao_estrita(partes[2]):
        return False
    try:
        atual = raiz
        for parte in partes:
            atual = atual / parte
            if atual.is_symlink() or not atual.is_dir():
                return False
        if pasta.resolve(strict=True) != pasta or os.lstat(pasta).st_dev != os.lstat(raiz).st_dev:
            return False
    except OSError:
        return False
    texto = _ler_limitado(pasta / ".claude-plugin" / "plugin.json", LIMITE_PLUGIN_JSON)
    try:
        dados = json.loads(texto) if texto is not None else None
    except ValueError:
        return False
    return isinstance(dados, dict) and dados.get("name") == "forge" and dados.get("version") == partes[2]


def candidatas_do_cache(casa_):
    """As pastas do Forge no cache que passam na forma, em ordem de versão. Só lê."""
    raiz = raiz_do_cache(casa_)
    if raiz is None:
        return []
    achadas = []
    try:
        mercados = sorted(raiz.iterdir())
    except OSError:
        return []
    for mkt in mercados:
        try:
            versoes = sorted((mkt / "forge").iterdir()) if not mkt.is_symlink() and (mkt / "forge").is_dir() else []
        except OSError:
            continue
        achadas += [p for p in versoes if pasta_do_forge_valida(p, raiz)]
    return sorted(achadas, key=lambda p: _versao_estrita(p.name))


def caminhos_em_uso(casa_):
    """Os caminhos reais de todo `installPath` do installed_plugins.json (todas as chaves e escopos), ou None se não deu para
    conferir: arquivo ausente, grande, fora da forma, ou um `installPath` que não resolve (CM-5)."""
    texto = _ler_limitado(Path(casa_) / ".claude" / "plugins" / "installed_plugins.json", LIMITE_INSTALADOS)
    try:
        dados = json.loads(texto) if texto is not None else None
    except ValueError:
        return None
    plugins = dados.get("plugins") if isinstance(dados, dict) and dados.get("version") == 2 else None
    if not isinstance(plugins, dict) or not all(isinstance(v, list) for v in plugins.values()):
        return None
    caminhos = []
    for entradas in plugins.values():
        for entrada in entradas:
            if not isinstance(entrada, dict) or not isinstance(entrada.get("installPath"), str):
                return None
            try:
                caminhos.append(Path(entrada["installPath"]).resolve(strict=True))
            except OSError:
                return None
    return caminhos


def _relacionados(a, b):
    """True se um caminho é o outro, está dentro dele ou o contém."""
    return a == b or a in b.parents or b in a.parents


def protegidas_da_sessao():
    """Os caminhos reais das cópias em uso agora: esta (RAIZ) e a do CLAUDE_PLUGIN_ROOT, se houver (CM-4)."""
    caminhos = [RAIZ]
    if os.environ.get("CLAUDE_PLUGIN_ROOT"):
        caminhos.append(Path(os.environ["CLAUDE_PLUGIN_ROOT"]))
    reais = []
    for c in caminhos:
        try:
            reais.append(c.resolve(strict=True))
        except OSError:
            continue
    return reais


def fora_de_uso(candidatas, em_uso, protegidas):
    """As candidatas que podem sair: fora de todo `installPath` e das `protegidas`, e nunca uma das MANTER_MAIORES maiores (CM-13)."""
    if em_uso is None:
        return []
    maiores = set(sorted(candidatas, key=lambda p: _versao_estrita(p.name))[-MANTER_MAIORES:])
    return [p for p in candidatas if p not in maiores and not any(_relacionados(p, u) for u in list(em_uso) + list(protegidas))]


def versoes_antigas_do_cache(casa_=None):
    """(lista que pode sair, em_uso): em_uso None quer dizer "não consegui conferir o que está em uso" (e a lista vem vazia)."""
    casa_ = casa_ or casa()
    em_uso = caminhos_em_uso(casa_)
    return fora_de_uso(candidatas_do_cache(casa_), em_uso, protegidas_da_sessao()), em_uso


def tamanho(pasta, teto=5.0):
    """Bytes da pasta pelo `lstat`, sem seguir atalho; None se passou de `teto` segundos (CM-11)."""
    fim, total = time.monotonic() + teto, 0
    for raiz, pastas, arquivos in os.walk(pasta, followlinks=False):
        if time.monotonic() > fim:
            return None
        for nome in arquivos + pastas:
            try:
                total += os.lstat(os.path.join(raiz, nome)).st_size
            except OSError:
                pass
    return total


def sem_controle(texto):
    """O texto sem caracteres de controle (nome de pasta vai à tela)."""
    return "".join(c if c.isprintable() else "?" for c in str(texto))


def remover_do_cache(lista, casa_=None):
    """Apaga uma pasta por vez, só as de `lista`, refazendo antes todas as conferências (a pasta pode ter mudado desde a lista,
    CM-7) e gravando a linha no registro antes de apagar (CM-12). Devolve (apagadas, puladas)."""
    casa_ = casa_ or casa()
    apagadas, puladas = [], []
    for pasta in lista:
        ainda = versoes_antigas_do_cache(casa_)[0]
        if pasta not in ainda:
            puladas.append(pasta)
            continue
        estado = pasta_de_estado()
        estado.mkdir(parents=True, exist_ok=True)
        with open(estado / "cache-removido.log", "a", encoding="utf-8") as log:
            log.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')}\t{sem_controle(pasta)}\t{sem_controle(pasta.name)}\n")
        try:
            shutil.rmtree(pasta)  # recusa atalho no topo e não segue atalho interno
            apagadas.append(pasta)
        except OSError:
            puladas.append(pasta)
    return apagadas, puladas
