#!/usr/bin/env python3
"""Forge: doutor (primeiro uso, F3) - roda as conferências rápidas do `forge doutor` ao abrir a sessão e uma vez por dia.

SessionStart: faz o diagnóstico rápido (local, sem rede, sem `gh`) e grava em `.forge/run/doutor`
`{"data", "problemas", "avisado"}`; nunca escreve no stdout (nele o SessionStart vira contexto do modelo, ADR 0003).
Antes, no SessionStart, soma as pastas de `caminhos_extra` ao fim do PATH da sessão pelo `CLAUDE_ENV_FILE` (E18.1, `caminhos_na_sessao`).
Stop: se a data do cache não é a de hoje, refaz o diagnóstico (uma vez por dia); se há problema ainda não avisado,
imprime só `{"systemMessage": "Forge doutor: ..."}` (uma linha, para o USUÁRIO, nunca `additionalContext`) e marca
como avisado. Também no Stop, uma vez por dia (consulta que falha não marca o dia), consulta as releases do Forge (`git ls-remote --tags`, 3 s, só https; cache em
`.forge/run/versao-nova`) e acrescenta à mesma linha o aviso de versão nova e, também uma vez por dia, o do relógio (desvio de mais de 300 s contra o `Date` do GitHub, só se a consulta de versão deu certo).
No Stop, também os avisos do FORGE-SEMPRE-ATUAL (ADR 0017), lidos do estado da ferramenta: o pendente (volta, fixação) uma vez, e o
adiamento repetido uma vez por contagem. E o aviso de versão parada (v0478 E69.3): 2 dias ou mais atrás da última versão vista,
um por dia, com a causa e o comando que a pessoa roda; medida em `.forge/run/versao-parada.log`.
Registro `.forge/run/abertura` (FORGE-VERSAO-NOVA-NAO-TRAVA-SESSAO, PR-1a): todo SessionStart o reescreve inteiro e o Stop marca
`atras_desde` uma vez só, com o relógio do sistema em UTC; ninguém o lê ainda. A consulta do dia também guarda na máquina
a prova de atraso da versão do plugin (`gravar_prova_na_maquina`, v049 E1.4284); ninguém a lê ainda. Tudo em ordem: silêncio. Só avisa: o conserto é do comando `forge doutor`, num terminal, com "s".
Erro interno: sai 0 e registra em `erros.log`. Só biblioteca padrão."""
import contextlib
import datetime
import json
import os
import re
import shlex
import stat
import sys
import time
from pathlib import Path

from _comum import PLUGIN, caminhos_extra, executar, forge_doutor, gravar_json, ler_json

LIMITE_LINHA = 200


def hoje():
    return os.environ.get("FORGE_HOJE") or time.strftime("%Y-%m-%d")  # FORGE_HOJE: só os testes


LIMITE_GIT = 3  # segundos por comando `git` do diagnóstico (o padrão do comando é 15)
ESPERA_APOS_FALHA = 600  # segundos sem nova tentativa depois de uma consulta que falhou (não custa 3 s por turno sem rede)
LIMITE_REDE = 3  # segundos da consulta diária às releases do Forge (a única parte que usa a rede, só no Stop)
# Estado do FORGE-SEMPRE-ATUAL: caminho fixo, nunca derivado de CLAUDE_PLUGIN_DATA (ADR 0017, seção 5.1 do desenho).
ESTADO_SEMPRE_ATUAL = (".claude", "plugins", "data", "forge-forge", "forge", "sempre-atual")
LIMITE_ESTADO = 1024 * 1024
ADIADO_AVISA_A_PARTIR_DE = 2  # um adiamento só é a regra funcionando; o repetido não fica mudo (seção 3)
PARADO_AVISA_A_PARTIR_DE = 2  # dias atrás da versão vista: um dia de sessão viva é normal; constante, o projeto não desliga (E69.3)
NOME_DO_ESCOPO = {"user": "usuário", "project": "projeto", "local": "local"}
PROVA_DA_MAQUINA = "versao-nova.json"  # em `~/.forge/maquina`: uma entrada por versão do plugin atrasada
ESPERA_DA_MAQUINA = 0.5  # segundos pela trava da máquina: presa por outro processo, ela não gasta os 10 s do Stop (ataque S17)
LIMITE_ABERTURA = 4096  # bytes do registro `abertura` que o Stop aceita ler; maior que isso vale como fora da forma (V1.2b)


def agora_utc():
    """Relógio do sistema em UTC para o registro `abertura` (D3): nunca `hoje()` nem variável de ambiente; os testes trocam esta função."""
    return time.gmtime()


def ler_cache(hook):
    try:
        estado = ler_json(hook.run() / "doutor", {})
    except ValueError:
        return {}
    return estado if isinstance(estado, dict) else {}


def diagnosticar(raiz):
    """O diagnóstico em si, FORA da trava (o `git` pode demorar)."""
    modulo = forge_doutor()
    modulo.LIMITE_GIT = LIMITE_GIT
    return [p.texto for p in modulo.diagnosticar(raiz, rapido=True)]


def registrar(hook, problemas, avisar):
    """Sob a trava: relê o cache, decide se avisa e grava, tudo de uma vez (duas sessões não avisam duas vezes).
    Devolve os problemas a mostrar ao usuário, ou None."""
    with hook.trava():
        antigo = ler_cache(hook)
        igual = antigo.get("data") == hoje() and antigo.get("problemas") == problemas
        avisado = bool(igual and antigo.get("avisado"))
        avisa = avisar and bool(problemas) and not avisado
        gravar_json(hook.run() / "doutor", {"data": hoje(), "problemas": problemas, "avisado": avisado or avisa})
    return problemas if avisa else None


def ler_cache_versao(hook):
    try:
        estado = ler_json(hook.run() / "versao-nova", {})
    except ValueError:
        return {}
    return estado if isinstance(estado, dict) else {}


def superficie_de(raiz):
    """`forge` se a raiz é o clone do Forge (a sessão de quem edita a fábrica), `projeto` nos demais: muda onde a versão nova entra."""
    try:
        nome = json.loads((raiz / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("name")
    except (OSError, ValueError, AttributeError):
        nome = None
    return "forge" if nome == "forge" else "projeto"


def patch_sem_guarda_do_dia(hook, forge_versoes, resultado, limite):
    """True só se a consulta de hoje deu `defasada` e toda tag do intervalo tem a marca de sem guarda, com
    a mesma `ultima` nas duas consultas (V1.1d (c)); na dúvida, False (V1.1f)."""
    if resultado["estado"] != "defasada":
        return False
    try:
        marcado, erro = forge_versoes.patch_sem_guarda(forge_versoes.url_do_forge(), resultado["atual"], limite, resultado["ultima"])
    except Exception as falha:  # noqa: BLE001 - a prova que quebra não come o aviso de versão nova
        hook.registrar_erro(falha)
        return False
    return marcado is True and erro is None


@contextlib.contextmanager
def trava_da_maquina(caminho):
    """A mesma trava do `_maquina.trava`, mas com prazo: quem só lê a pasta também consegue segurá-la (ataque S17)."""
    import fcntl
    with open(caminho, "a", encoding="utf-8") as f:
        fim = time.monotonic() + ESPERA_DA_MAQUINA
        while True:
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= fim:
                    raise TimeoutError(f"{caminho} presa por outro processo: a prova de versão da máquina não foi gravada") from None
                time.sleep(0.02)
        yield


def gravar_prova_na_maquina(hook, resultado):
    """A prova de atraso da consulta do dia em `~/.forge/maquina`, que a cópia do projeto não alcança (v049 E1.4284). Só o resultado em
    memória, nunca o cache do projeto, e só na entrada da versão que consultou: `defasada` a grava, `em_dia` com tag a apaga, o resto
    não toca. Com `FORGE_REPO_URL`, o endereço não é o do Forge publicado e não vale para a máquina. A falha não come o aviso."""
    defasada, atual, ultima = resultado["estado"] == "defasada", resultado["atual"], resultado["ultima"]
    if "FORGE_REPO_URL" in os.environ or not (defasada or (resultado["estado"] == "em_dia" and ultima)):
        return
    try:
        import _maquina
        with trava_da_maquina(_maquina.pasta() / ".trava"):
            antes = _maquina.ler(PROVA_DA_MAQUINA)
            depois = {versao: prova for versao, prova in antes.items() if versao != atual}
            if defasada:
                depois[atual] = {"defasado": True, "atual": atual, "ultima": ultima}
            if depois != antes:
                _maquina.gravar(PROVA_DA_MAQUINA, depois)
    except Exception as erro:  # noqa: BLE001 - a pasta ruim ou a trava presa não come o aviso nem a prova do projeto
        hook.registrar_erro(erro)


def aviso_de_versao_nova(hook, superficie="projeto"):
    """Uma consulta por dia (cache `.forge/run/versao-nova`), FORA da trava; devolve a frase de aviso se saiu versão nova que ainda
    não foi dita (uma vez por versão, não por dia: o mesmo par `atual`/`ultima` já avisado em outro dia fica em silêncio); senão
    None. Consulta desligada ou em dia: silêncio e o dia fica marcado. Consulta que
    FALHA (sem rede) não marca o dia: tenta de novo daqui a `ESPERA_APOS_FALHA` s. O cache também diz, para o `forge-check`, se o
    plugin está atrás (`defasado`, com `atual` e `ultima`) e se o atraso é só de correção sem guarda (`patch_sem_guarda`, sempre da
    consulta do dia, nunca herdado). As duas consultas dividem o mesmo `LIMITE_REDE`: o Stop inteiro tem 10 s."""
    agora = time.time()
    with hook.trava():
        antigo = ler_cache_versao(hook)
        if antigo.get("data") == hoje():
            texto, avisa = str(antigo.get("texto") or ""), bool(antigo.get("texto")) and not antigo.get("avisado")
            if avisa:
                gravar_json(hook.run() / "versao-nova", {**antigo, "avisado": True})
            return texto if avisa else None
        falhou_em = antigo.get("falhou_em")
        if isinstance(falhou_em, (int, float)) and 0 <= agora - falhou_em < ESPERA_APOS_FALHA:
            return None
    sys.path.insert(0, str(PLUGIN / "bin"))
    import forge_versoes
    inicio = time.monotonic()
    resultado = forge_versoes.consultar_versao(LIMITE_REDE)
    sem_guarda = patch_sem_guarda_do_dia(hook, forge_versoes, resultado, LIMITE_REDE - (time.monotonic() - inicio))
    gravar_prova_na_maquina(hook, resultado)
    with hook.trava():  # outra sessão pode ter consultado enquanto esta esperava a rede
        antigo = ler_cache_versao(hook)
        if resultado["estado"] == "falhou":
            if antigo.get("data") != hoje():
                # sem `data` de hoje: o dia não fica marcado; a marca de outro dia não vale para a versão de hoje
                gravar_json(hook.run() / "versao-nova", {**antigo, "patch_sem_guarda": False, "falhou_em": agora})
            return None
        if antigo.get("data") == hoje():
            texto, avisado = str(antigo.get("texto") or ""), bool(antigo.get("avisado"))
        else:
            defasada = resultado["estado"] == "defasada"
            texto = forge_versoes.texto_de_versao_nova(resultado["atual"], resultado["ultima"], superficie) if defasada else ""
            avisado = defasada and antigo.get("avisado") is True and (antigo.get("atual"), antigo.get("ultima")) == (
                resultado["atual"], resultado["ultima"])  # a mesma versão nova já dita num dia anterior não volta amanhã
        avisa = bool(texto) and not avisado
        novo = antigo if antigo.get("data") == hoje() else {
            "data": hoje(), "texto": texto, "defasado": resultado["estado"] == "defasada",
            "atual": resultado["atual"], "ultima": resultado["ultima"], "patch_sem_guarda": sem_guarda}
        if novo is not antigo and resultado["estado"] == "desligada":
            novo["consulta"] = "desligada"  # o `forge-check` diz `versão não conferida`, não fica mudo
            if antigo.get("defasado") is True and antigo.get("atual") == resultado["atual"]:
                novo.update(defasado=True, ultima=antigo.get("ultima", ""))  # consulta desligada não apaga uma prova de atraso
        gravar_json(hook.run() / "versao-nova", {**novo, "avisado": avisado or avisa})
    return texto if avisa else None


def aviso_de_relogio(hook):
    """Uma vez por dia, no mesmo cache `versao-nova` (chave `relogio`): confere o relógio contra o `Date` do GitHub, FORA da trava, e devolve
    a frase se o desvio passa de 300 s e ainda não foi dita hoje. Só roda se a consulta de versão do dia deu certo (e não está desligada).
    Consulta que falha não marca o dia: tenta de novo daqui a `ESPERA_APOS_FALHA` s. O desvio nunca é gravado, só a frase."""
    agora = time.time()
    with hook.trava():
        antigo = ler_cache_versao(hook)
        if antigo.get("data") != hoje() or antigo.get("consulta") == "desligada":
            return None
        registro = antigo.get("relogio")
        if isinstance(registro, dict) and registro.get("data") == hoje():
            texto, avisa = str(registro.get("texto") or ""), bool(registro.get("texto")) and not registro.get("avisado")
            if avisa:
                gravar_json(hook.run() / "versao-nova", {**antigo, "relogio": {**registro, "avisado": True}})
            return texto if avisa else None
        falhou_em = antigo.get("relogio_falhou_em")
        if isinstance(falhou_em, (int, float)) and 0 <= agora - falhou_em < ESPERA_APOS_FALHA:
            return None
    sys.path.insert(0, str(PLUGIN / "bin"))
    import forge_versoes
    desvio = forge_versoes.desvio_do_relogio(forge_versoes.url_do_forge(), LIMITE_REDE)
    with hook.trava():
        antigo = ler_cache_versao(hook)
        if desvio is None:
            if not (isinstance(antigo.get("relogio"), dict) and antigo["relogio"].get("data") == hoje()):
                gravar_json(hook.run() / "versao-nova", {**antigo, "relogio_falhou_em": agora})  # sem `relogio` de hoje: o dia não fica marcado
            return None
        texto = forge_versoes.texto_de_relogio(desvio)
        novo = {k: v for k, v in antigo.items() if k != "relogio_falhou_em"}
        novo["relogio"] = {"data": hoje(), "texto": texto, "avisado": bool(texto)}
        gravar_json(hook.run() / "versao-nova", novo)
    return texto or None


def frases_do_sempre_atual(estado):
    """As frases ainda não ditas do estado da ferramenta, marcando-as no próprio `estado` (o chamador grava). Devolve (frases, mudou)."""
    frases = []
    aviso = estado.get("aviso")
    if isinstance(aviso, dict) and isinstance(aviso.get("texto"), str) and aviso["texto"].strip() and not aviso.get("avisado"):
        frases.append("Forge: " + " ".join(aviso["texto"].split()))
        aviso["avisado"] = True
    adiamentos = estado.get("adiamentos")
    for escopo, reg in sorted(adiamentos.items()) if isinstance(adiamentos, dict) else ():
        n = reg.get("n") if isinstance(reg, dict) else None
        if not isinstance(n, int) or isinstance(n, bool) or n < ADIADO_AVISA_A_PARTIR_DE or reg.get("avisado") == n:
            continue
        desde = " ".join(str(reg.get("desde", "?")).split())[:32]
        frases.append(f"Forge adiado {n} vezes desde {desde} (trabalho em curso; escopo {NOME_DO_ESCOPO.get(escopo, '?')})")
        reg["avisado"] = n
    return frases, bool(frases)


def pasta_do_sempre_atual():
    """A pasta de estado da ferramenta (o HOME do ambiente, como ela), ou None se falta ou não é própria (link, outro dono)."""
    pasta = Path.home().joinpath(*ESTADO_SEMPRE_ATUAL)
    try:
        st = os.lstat(pasta)
    except OSError:
        return None
    if stat.S_ISLNK(st.st_mode) or not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid():
        return None
    return pasta


def causa_da_parada(fv, raiz, carregada):
    """(causa, extra), só por leitura: a sessão atrás da instalada; senão a última linha do registro da ferramenta que falhou;
    senão o adiamento; senão a abertura sem o atalho (também quando nada é legível, R2 do desenho)."""
    instalada = fv.versao_instalada(Path.home(), raiz)
    if instalada and fv.versao_de(instalada) > fv.versao_de(carregada):
        return "sessao-antiga", instalada
    pasta = pasta_do_sempre_atual()
    if pasta is None:
        return "sem-atalho", ""
    registro = (fv._ler_limitado(pasta / "registro.log", 4 * LIMITE_ESTADO) or "").strip().splitlines()
    registro = [linha for linha in registro if "\tfalhou:modelo:" not in linha]  # é da branch do modelo, não da atualização do plugin
    resultado = registro[-1].split("\t")[-1].split(":") if registro else [""]
    if resultado[0] == "falhou":
        etapa = resultado[1] if len(resultado) > 1 else ""
        return "falhou", etapa if re.fullmatch(r"[a-z0-9-]{1,32}", etapa) else "?"
    try:
        estado = json.loads(fv._ler_limitado(pasta / "estado.json", LIMITE_ESTADO) or "{}")
    except ValueError:
        estado = {}
    adiamentos = estado.get("adiamentos") if isinstance(estado, dict) else None
    vezes = [r["n"] for r in adiamentos.values() if isinstance(r, dict) and type(r.get("n")) is int] if isinstance(adiamentos, dict) else []
    return ("adiada", str(max(vezes))) if vezes and max(vezes) > 0 else ("sem-atalho", "")


def medir(hook, estado, alcancada):
    """Uma linha `versao · vista_em · avisada_em · causa · alcancada_em` em `.forge/run/versao-parada.log` (só mede, nada decide)."""
    campos = [str(estado.get(c)) for c in ("versao", "vista_em", "avisada_em", "causa")] + [alcancada]
    fd = os.open(hook.run() / "versao-parada.log", os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o644)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        f.write(" · ".join(campos) + "\n")


def aviso_de_versao_parada(hook, raiz, superficie):
    """A sessão atrás da última versão vista (`ultima` do cache `versao-nova`) há `PARADO_AVISA_A_PARTIR_DE` dias ou mais: uma frase
    por dia, com a causa e o comando, e outra no mesmo dia se a causa mudar. Sem rede vale o `ultima` guardado, com a data dele.
    Estado em `.forge/run/versao-parada` (`versao`, `vista_em`, `avisada_em`, `causa`); a sessão que alcança a versão fecha a medida."""
    sys.path.insert(0, str(PLUGIN / "bin"))
    import forge_versoes as fv
    carregada = fv.versao_do_plugin()
    agora = fv.versao_de(carregada)
    texto = None
    with hook.trava():
        cache = ler_cache_versao(hook)
        try:
            estado = ler_json(hook.run() / "versao-parada", {})
        except ValueError:
            estado = {}
        estado = estado if isinstance(estado, dict) else {}
        novo, vista = dict(estado), fv.versao_de(str(estado.get("versao", "")))
        if vista and agora and agora >= vista:
            if estado.get("avisada_em"):
                medir(hook, estado, hoje())
            novo = {}
        ultima = fv.versao_de(str(cache.get("ultima", "")))
        if ultima and agora and ultima > agora:
            main = ".".join(map(str, ultima))
            if novo.get("versao") != main:
                novo = {"versao": main, "vista_em": hoje()}
            try:
                dias = (datetime.date.fromisoformat(hoje()) - datetime.date.fromisoformat(str(novo.get("vista_em")))).days
            except ValueError:
                novo, dias = {"versao": main, "vista_em": hoje()}, 0
            causa, extra = causa_da_parada(fv, raiz, carregada) if dias >= PARADO_AVISA_A_PARTIR_DE else ("", "")
            if causa and (novo.get("avisada_em"), novo.get("causa")) != (hoje(), causa):
                texto = fv.texto_de_versao_parada(causa, dias, carregada, main, extra, superficie)
                data = str(cache.get("data", ""))
                if data != hoje() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", data):
                    texto += f" (main vista em {data}, sem conferir hoje)"
                novo.update(avisada_em=hoje(), causa=causa)
                medir(hook, novo, "-")
        if novo != estado:
            gravar_json(hook.run() / "versao-parada", novo)
    return texto


def avisos_do_sempre_atual():
    """FORGE-SEMPRE-ATUAL (ADR 0017): lê o `estado.json` da ferramenta e marca o que disse, sob a trava dela (`.trava`, sem esperar).
    Com a ferramenta rodando, ou pasta que não é própria (link, outro dono), fica para o próximo Stop; nunca cria a pasta."""
    import fcntl
    pasta = pasta_do_sempre_atual()
    if pasta is None:
        return []
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(pasta / ".trava", os.O_RDWR | os.O_CREAT | nofollow, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            return []
        try:
            with open(os.open(pasta / "estado.json", os.O_RDONLY | nofollow), encoding="utf-8") as f:
                estado = json.loads(f.read(LIMITE_ESTADO + 1))
        except (OSError, ValueError):
            return []
        if not isinstance(estado, dict):
            return []
        frases, mudou = frases_do_sempre_atual(estado)
        if mudou:
            tmp = pasta / f".estado.json.doutor.{os.getpid()}"
            with open(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | nofollow, 0o600), "w", encoding="utf-8") as f:
                json.dump(estado, f, ensure_ascii=False, indent=2)
            os.replace(tmp, pasta / "estado.json")
        return frases
    finally:
        os.close(fd)


def caminhos_na_sessao(hook, raiz):
    """E18.1 (0.45.7): as pastas de `caminhos_extra` (.forge/config.json) vão ao fim do PATH dos comandos do Bash da sessão, pelo
    arquivo de ambiente que o Claude Code dá ao SessionStart (`CLAUDE_ENV_FILE`), com a conferência do `_comum.caminhos_extra`; a
    pasta que não passa fica de fora, com aviso no erros.log. Sem o arquivo ou sem pasta boa, nada muda; a mesma linha não se repete
    (resume e compact)."""
    destino = os.environ.get("CLAUDE_ENV_FILE")
    if not destino:
        return
    pastas, avisos = caminhos_extra(raiz)
    for aviso in avisos:
        hook.registrar_escape(aviso)
    if not pastas:
        return
    texto = 'export PATH="$PATH"' + "".join(":" + shlex.quote(p) for p in pastas) + "\n"
    try:
        with open(destino, encoding="utf-8") as f:
            antes = f.read()
    except FileNotFoundError:
        antes = ""
    if texto in antes.splitlines(keepends=True):
        return
    separador = "\n" if antes and not antes.endswith("\n") else ""
    with open(destino, "a", encoding="utf-8") as f:
        f.write(separador + texto)


def linha(problemas):
    n = len(problemas)
    primeiro = " ".join(problemas[0].split())
    texto = f"Forge doutor: {n} {'coisa' if n == 1 else 'coisas'} para ver — {primeiro}"
    cauda = " (rode: forge doutor)"
    return texto[: LIMITE_LINHA - len(cauda) - 1] + "…" + cauda if len(texto) + len(cauda) > LIMITE_LINHA else texto + cauda


def ler_abertura(hook):
    """O registro `abertura` sem seguir link (V1.2b) e sem parar numa fila (O_NONBLOCK), até `LIMITE_ABERTURA` bytes; fora da forma: None."""
    try:
        fd = os.open(hook.run() / "abertura", os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            bruto = f.read(LIMITE_ABERTURA + 1)
        registro = json.loads(bruto) if len(bruto) <= LIMITE_ABERTURA else None
    except (OSError, ValueError):
        return None
    return registro if isinstance(registro, dict) else None


def gravar_abertura(hook):
    """Todo SessionStart, qualquer `source` (V1.3e): reescreve `abertura` inteira, nunca mesclada com a antiga (V1.2c), lendo o cache e
    gravando sob a trava (V1.2d), só por `gravar_json` (V1.2b). Cache ausente ou sem versão: `ultima_vista` null. O registro velho não
    pode valer pela sessão nova (V1.2e-b), e o Stop de outra pode regravá-lo depois da anulação do `principal`: é anulado de novo antes
    da trava, que presa ou numa fila para o hook até o `timeout` (E1.3554), e outra vez se a leitura ou a gravação falha."""
    anular_abertura(hook)
    sys.path.insert(0, str(PLUGIN / "bin"))
    import forge_versoes as fv
    with hook.trava():  # a que não abre (`.trava` virou pasta) sobe ao `principal`, que registra o erro
        try:
            ultima = str(ler_cache_versao(hook).get("ultima", ""))
            registro = {"em": time.strftime("%Y-%m-%dT%H:%M:%S", agora_utc()), "versao": fv.versao_do_plugin(),
                        "ultima_vista": ultima if fv.versao_de(ultima) else None, "atras_desde": None}
            gravar_json(hook.run() / "abertura", registro)
        except OSError as erro:
            hook.registrar_erro(erro)
            anular_abertura(hook)


def anular_abertura(hook):
    """Troca `abertura` por `null`, que os leitores tratam como ausente, sem seguir link. O nome fica no disco: ausente, o runtime do
    sandbox o criaria vazio e 0444 (`preparar_controle`). Se o `null` não grava, apaga; o que nem sai não derruba o hook."""
    try:
        pasta = hook.run()
    except OSError:  # o `run()` falha também num acessório (o `.gitignore`), com a pasta no lugar (E1.3735)
        pasta = hook.copia_principal() / ".forge" / "run"
    registro = pasta / "abertura"
    try:
        gravar_json(registro, None)
    except OSError:
        with contextlib.suppress(OSError):
            os.unlink(registro)


def marcar_atras_desde(hook):
    """No Stop, sob a trava (V1.2d): a primeira vez que o cache mostra `ultima` acima da `ultima_vista` da abertura, grava a data UTC
    (D3) em `atras_desde`, uma vez só (V1.3b). O registro sai dos quatro campos lidos e só se `em` e `versao` seguem os da leitura."""
    sys.path.insert(0, str(PLUGIN / "bin"))
    import forge_versoes as fv
    with hook.trava():
        lido = ler_abertura(hook)
        if not lido or lido.get("atras_desde") is not None:
            return
        vista, ultima = fv.versao_de(str(lido.get("ultima_vista"))), fv.versao_de(str(ler_cache_versao(hook).get("ultima", "")))
        if not (vista and ultima and ultima > vista):
            return
        agora = ler_abertura(hook)
        if not agora or (agora.get("em"), agora.get("versao")) != (lido.get("em"), lido.get("versao")):
            return
        gravar_json(hook.run() / "abertura", {"em": lido.get("em"), "versao": lido.get("versao"),
                                              "ultima_vista": lido.get("ultima_vista"),
                                              "atras_desde": time.strftime("%Y-%m-%d", agora_utc())})


def preparar_controle(hook):
    """SANDBOX-TRAVA-CONTROLE (A2 da segurança): os arquivos negados ao Bash existem antes do primeiro comando da sessão.
    Ausente, o runtime do sandbox o criaria vazio e 0444 no disco. Só cria o que falta, nunca regrava o que existe.
    `versao-nova` e `abertura` (VERSAO-NOVA-FORJADA-DERRUBA-VD3, D1 da lista v2): `{}` e `null` valem como ausentes para os leitores."""
    run = hook.run()
    for nome, conteudo in (("agentes.json", {"agentes": []}), ("pesado.json", None), ("versao-nova", {}), ("abertura", None)):
        if not os.path.lexists(run / nome):
            gravar_json(run / nome, conteudo)


def principal(hook):
    evento = hook.campo("hook_event_name")
    if evento not in ("SessionStart", "Stop"):
        return
    raiz = hook.projeto(hook.cwd())
    if raiz is None:
        return
    if evento == "SessionStart":  # inclusive resume e compact: reexamina sem reabrir o aviso de hoje
        anular_abertura(hook)  # antes de tudo: o erro em qualquer passo abaixo não deixa valer o registro velho (E1.3735)
        caminhos_na_sessao(hook, raiz)
        try:
            preparar_controle(hook)
        except OSError as erro:  # o aviso do doutor não cai por isso; o erro vai ao erros.log
            hook.registrar_erro(erro)
        try:
            gravar_abertura(hook)
        except OSError as erro:  # a trava que falha não derruba o diagnóstico
            hook.registrar_erro(erro)
        registrar(hook, diagnosticar(raiz), avisar=False)
        return
    with hook.trava():  # cache de hoje: decide e marca "avisado" na mesma trava
        estado = ler_cache(hook)
        valido = estado.get("data") == hoje() and isinstance(estado.get("problemas"), list)
        problemas = [str(p) for p in estado["problemas"]] if valido else []
        avisa = valido and bool(problemas) and not estado.get("avisado")
        if avisa:
            estado["avisado"] = True
            gravar_json(hook.run() / "doutor", estado)
    mostrar = problemas if avisa else None
    if not valido:  # primeira vez hoje: diagnostica fora da trava e decide de novo, relendo o cache
        mostrar = registrar(hook, diagnosticar(raiz), avisar=True)
    partes = [linha(mostrar)] if mostrar else []
    try:
        partes += avisos_do_sempre_atual()
    except OSError as erro:  # a falha ao ler ou gravar o estado da ferramenta não come os outros avisos
        hook.registrar_erro(erro)
    nova = aviso_de_versao_nova(hook, superficie_de(raiz))
    if nova:
        partes.append(nova)
    try:
        marcar_atras_desde(hook)
    except OSError as erro:  # o registro que falha não come os avisos
        hook.registrar_erro(erro)
    try:
        parada = aviso_de_versao_parada(hook, raiz, superficie_de(raiz))
    except OSError as erro:  # a falha ao ler ou medir não come o aviso de versão nem o do relógio
        hook.registrar_erro(erro)
        parada = None
    if parada:
        partes.append(parada)
    try:
        relogio = aviso_de_relogio(hook)
    except OSError:  # a falha ao gravar o relógio não pode comer o aviso de versão, que já está marcado como dito
        relogio = None
    if relogio:
        partes.append(relogio)
    if partes:
        print(json.dumps({"systemMessage": " · ".join(partes)}, ensure_ascii=False))


if __name__ == "__main__":
    executar("doutor", principal)
    sys.exit(0)
