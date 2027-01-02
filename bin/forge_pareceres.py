"""G2.1 (pedido v0481, ADR 0019): a escrita do parecer de portão como comentário do PR e status do commit, pelo `gh` da sessão
(grátis; R-CUSTO), a leitura do G2.2 (`ler`, no head) e a do C2a (`vigentes`, nos commits do PR), que o `forge-check pr` chama
só com a lista fechada da transição na develop do `origin` (C2b, `lista_fechada`). A conta aceita é a dona do `origin` (M1.4), e cada publicação fica registrada na pasta de controle da máquina (M4.1). Erro, saída ilegível ou sem `gh`:
`Recusa`, nada a mais se grava (falha fechada)."""
import hashlib
import importlib.machinery
import importlib.util
import json
import os
import re
import shlex
import subprocess
import sys
import time
from pathlib import Path

ESPERAS = (1, 2, 4, 8, 15)  # segundos entre as leituras do comentário recém-criado que dá 404 (E900.556): 30 s ao todo
CONTEXTOS = {"review": "parecer-review", "qa": "parecer-qa", "revisao-seguranca": "parecer-seguranca",
             "revisao-devops": "parecer-devops"}  # lista fechada, sem barra (ADR 0019, seção 2; M2.1)
AGREGADO = "pareceres"
PRAZO_DA_CONFERENCIA = 120  # segundos do git fsck antes de aprovar (E900.1817); numa cópia do Forge leva uns 10
ESTADOS = {"aprovado": "success", "riscos-aceitos": "success", "reprovado": "failure"}
TETO_DA_DESCRICAO = 140  # limite do GitHub; acima, recusa (M7.1)
DESCRICAO_APROVADA = re.compile(r"^(aprovado|riscos-aceitos) · sha256 [0-9a-f]{64} · ")
# M18.1 (A1: sem http://). E900.954: só a forma que o git lê igual. No ssh, o usuário é lista fechada; depois
# do host, `/` com esquema e `:` sem ele. Forma nova entra na tabela do test_hook_parecer_git_limpo
USUARIO_SSH = r"[A-Za-z0-9_][A-Za-z0-9._-]*@"
REMOTO = re.compile(rf"(?:https://(?:[^@/?#]+@)?(?=[^/:]+/)|ssh://(?:{USUARIO_SSH})?(?=[^/:]+/)|{USUARIO_SSH}(?=[^/:]+:))"
                    r"([^/:@?#%\[\]]+)[:/]([^/]+)/([^/]+?)(?:\.git)?/?")
URL_DO_PR = re.compile(r"https://([^/]+)/([^/]+)/([^/]+)/pull/[0-9]+")
URL_DO_COMENTARIO = re.compile(r"https://([^/]+)/([^/]+)/([^/]+)/pull/([0-9]+)#issuecomment-([0-9]+)")  # M6.1
DESCRICAO = re.compile(r"(aprovado|riscos-aceitos|reprovado) · sha256 ([0-9a-f]{64}) · [0-9]+ bloqueantes · [0-9]+ recomendados")
REGISTRO = "pareceres-publicados.jsonl"  # M4.1, na pasta de controle
LISTA_FECHADA = ".github/pareceres-lista-fechada.json"  # M20.1, gravada no C5a; o mesmo nome do hook `conformidade` (C1b-2)
# E900.2078: (forma do motivo, causa, correção) da publicação não confirmada; vale a primeira que casar
CORRECOES = tuple((re.compile(forma), causa, correcao) for forma, causa, correcao in (
    (r"^o `origin` da cópia", "o `origin` não se lê", "aponte o `origin` da cópia para o repositório do PR e rode de novo"),
    (r"^(registro de publicação|pasta de controle)", "o registro local não se lê",
     f"confira o arquivo {REGISTRO} na pasta de controle (`.forge/run/`) e rode de novo"),
    (r"\(HTTP 4[0-9][0-9]\)|gh auth login", "o GitHub recusou a leitura",
     "confira a conta do `gh` (`gh auth status`) e se o commit foi enviado ao repositório do `origin`, e rode de novo"),
    (r'error connecting|(Get|Post) "https:|\(TimeoutExpired\)', "sem resposta do GitHub", "confira a rede e rode de novo"),
    (r"", "sem resposta do GitHub que se leia", "resolva o motivo entre parênteses e rode de novo")))
SEM_CONFIG_DA_COPIA = ("--no-replace-objects",  # RQ1 da M10.2: o git replace da cópia não troca o commit nem o blob lidos
                       "-c", "core.sshCommand=ssh", "-c", "core.askPass=",  # E1.3504: programas da config da cópia
                       "-c", "core.alternateRefsCommand=true",  # o vazio seria erro no stderr; o `true` não anuncia nenhum ref
                       "-c", "help.autocorrect=0",  # o nome que falta não vira um apelido parecido da cópia
                       "-c", "safe.bareRepository=explicit",  # o repositório nu versionado numa subpasta não é a cópia
                       # o transporte liberado na `GIT_ALLOW_PROTOCOL` aceita o apelido `remote-<nome>` da cópia; com o `!`, porque
                       # `false` sozinho seria outro subcomando do git, que a cópia também redefine
                       *(x for nome in ("file", "ssh", "https", "none") for x in ("-c", f"alias.remote-{nome}=!false")),
                       "-c", "core.hooksPath=/dev/null", "-c", "core.fsmonitor=", "-c", "protocol.ext.allow=never")  # A3 do #947
FILTROS_DA_COPIA = r"^(filter[.].*[.](clean|smudge|process|required)|diff[.].*[.]textconv)$"  # E1.801, como o GIT_FILTRO do forge-check
# E1.3504: mais todo apelido e o evento dos ganchos da config (`hook.<nome>.command`, do git 2.54 em diante, fora do alcance do
# `core.hooksPath`)
PROGRAMAS_DA_COPIA = r"^alias[.]|^hook[.].*[.]event$|" + FILTROS_DA_COPIA
# E1.3504: só estes falam com o remoto. O `--upload-pack` vence o da config da cópia (o `-c` não: o git usa o primeiro valor); o
# submódulo tem config própria, que o `-c` não alcança, e a manutenção automática roda o `gc.recentObjectsHook`. A ordem importa: o
# `--upload-pack` é sempre o primeiro, porque o `rede_do_usuario` o tira pela posição quando a cópia não define `remote.*.uploadpack`
OPCOES_DE_REDE = {"ls-remote": ("--upload-pack=git-upload-pack",),
                  "fetch": ("--upload-pack=git-upload-pack", "--no-recurse-submodules", "--no-auto-maintenance")}
# E900.61: o que o `ls-remote` e o `fetch` do `git()` do forge-check rodam a partir da config; os ganchos são do `git_sem_filtros` de lá.
# E900.101: mais a política de protocolo, que o `rede_do_usuario` lê junto. E1.4219: mais o http, que o `git_lido` também lê, e os ganchos
HTTP_E_PROXY = r"^(http[.].*|remote[.].*[.]proxy(authmethod)?)$"
PROGRAMAS_DE_REDE = (r"^(core[.](sshcommand|askpass|alternaterefscommand)|credential[.](.*[.])?helper|alias[.].*|"
                     r"remote[.].*[.]uploadpack|protocol[.](.*[.])?allow|hook[.].*[.].*)$|" + HTTP_E_PROXY)
# E900.1362: o que troca o endereço dos remotos; na config da cópia, a entrega recusa
TROCA_DE_ENDERECO = r"^url[.].*[.](push)?insteadof$"
# E900.1179: as únicas chaves do ambiente do git que o `git_lido` repassa; credencial, endereço, TLS e programa seguem fora
PROXY_DO_AMBIENTE = r"^http[.](.*[.])?proxy(authmethod)?$"
# E1.4219: o padrão do git para a chave http que nem o usuário define; fora daqui vale o vazio, que o git lê como ausente ou recusa
# (o comando falha com aviso, e a chave da cópia não vale)
HTTP_PADRAO = {b"sslverify": b"true", b"followredirects": b"initial", b"emptyauth": b"auto", b"useragent": b"git/2",
               b"postbuffer": b"1048576", b"maxrequests": b"5", b"minsessions": b"1", b"lowspeedlimit": b"0", b"lowspeedtime": b"0",
               b"keepaliveidle": b"-1", b"keepaliveinterval": b"-1", b"keepalivecount": b"-1",  # o -1 deixa o do curl
               b"maxretries": b"0", b"retryafter": b"10", b"maxretrytime": b"300"}
HTTP_SO_RESTRINGE = {b"sslverify": (b"true", b"yes", b"on", b"1"), b"followredirects": (b"false", b"no", b"off", b"0")}


# A lista única do que é parecer (v052 E900.1551): o `forge-check` lê daqui; a cópia do hook `conformidade` é conferida por teste.
PASTAS_DE_PARECER = ("docs/reviews/", "docs/qa/", "docs/security/", "docs/devops/")
SUBPASTAS_RECUSADAS = ("ameacas", "aceites")  # de docs/security/, pelo começo do nome e sem caixa (A2, A3 do E1.1807)
# O nome exato delas, para quem isenta: o nome parecido, que o `e_parecer` também recusa, segue cobrado como parecer
PASTAS_SEM_PARECER = tuple(f"docs/security/{subpasta}/" for subpasta in SUBPASTAS_RECUSADAS)


class Recusa(Exception):
    pass


class RegistroIlegivel(Recusa):
    """O registro de publicação existe e não se lê (E900.2078); sem a pasta de controle não há registro, e é só `Recusa`."""


class NaoAchado(Recusa):
    """O `gh` respondeu HTTP 404 (E900.556); quem captura `Recusa` segue recusando na hora."""


def e_parecer(caminho, raiz=None):
    """Predicado único (E1.1807): `caminho` do git, relativo à raiz, é arquivo de docs/{reviews,qa,security,devops}/, fora
    modelos `_*` e docs/security/{ameacas,aceites}*/ (como o gate do ci.yml). Falha fechada: `..`, `.`, segmento vazio, `\\` e,
    com `raiz`, ligação simbólica no caminho não são parecer (A1)."""
    partes = caminho.split("/")
    if "\\" in caminho or any(p in ("", ".", "..") for p in partes):
        return False
    if not caminho.startswith(PASTAS_DE_PARECER) or partes[-1].startswith("_"):
        return False
    if partes[1] == "security" and len(partes) > 3 and partes[2].casefold().startswith(SUBPASTAS_RECUSADAS):
        return False
    return raiz is None or not any(Path(raiz, *partes[:i]).is_symlink() for i in range(1, len(partes) + 1))


def normalizar(texto):
    """Fim de linha LF e sem espaço nas pontas, como o hook `autoria` mede e o GitHub devolve (M5.3)."""
    return texto.replace("\r\n", "\n").replace("\r", "\n").strip()


def descricao(veredito, texto, bloqueantes, recomendados):
    """`<veredito> · sha256 <64> · <n> bloqueantes · <n> recomendados` (ADR 0019, seção 2: sha256 inteiro); acima de 140, recusa."""
    d = (f"{veredito} · sha256 {hashlib.sha256(normalizar(texto).encode()).hexdigest()} · "
         f"{bloqueantes} bloqueantes · {recomendados} recomendados")
    if len(d) > TETO_DA_DESCRICAO:
        raise Recusa(f"descrição com {len(d)} caracteres, acima de {TETO_DA_DESCRICAO} (M7.1)")
    return d


def login(objeto):
    """O `login` em minúsculas do `creator` ou do `user` da API (o GitHub não distingue caixa); sem login de texto: None. Objeto
    que não é dict: AttributeError, que a leitura trata como resposta fora do contrato."""
    nome = (objeto or {}).get("login")
    return nome.lower() if isinstance(nome, str) else None


def contas_aceitas(raiz):
    """M1.4: a conta aceita é a dona do repositório do `origin` (o do PR, M18.1), nunca a de `gh api user`: outro `GH_TOKEN` no
    ambiente não vira aprovador."""
    return frozenset({repositorio_do_remoto(raiz)[1]})


def e_o_forge(pasta):
    """Cópia do Forge: o manifesto dele e nenhum `.forge/versao` (como `e_o_forge` do `forge-check`)."""
    try:
        manifesto = json.loads((pasta / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return False
    return isinstance(manifesto, dict) and manifesto.get("name") == "forge" and not (pasta / ".forge" / "versao").exists()


def pasta_de_controle(raiz):
    """M4.1: a pasta de controle da máquina, uma só para todos os clones: no Forge, `~/.forge-contrib/.forge/run/`; no projeto, o
    `.forge/run/` da cópia que contém `.forge/wt/` (ou o da própria cópia principal). Nunca o `.forge/run/` de um clone. `.forge`
    ou `run` por link, ou a pasta ausente: Recusa."""
    real, contrib = Path(os.path.realpath(raiz)), Path.home() / ".forge-contrib"
    wt = [i for i in range(len(real.parts) - 1) if real.parts[i:i + 2] == (".forge", "wt")]
    if real.is_relative_to(os.path.realpath(contrib)) or e_o_forge(real):
        base = contrib
    else:
        base = Path(*real.parts[:wt[0]]) if wt else real
    run = base / ".forge" / "run"
    if (base / ".forge").is_symlink() or run.is_symlink() or not run.is_dir():
        raise Recusa(f"pasta de controle {run} ausente ou por link; o registro de publicação mora nela (M4.1)")
    return run


def publicados(raiz):
    """{(sha, contexto, sha256, id do comentário)} do registro da pasta de controle; sem o arquivo, vazio; linha ilegível fica de
    fora; o registro por link: Recusa (M4.1)."""
    try:
        with open(os.open(pasta_de_controle(raiz) / REGISTRO, os.O_RDONLY | os.O_NOFOLLOW), encoding="utf-8") as f:
            linhas = f.read().splitlines()
    except FileNotFoundError:
        return set()
    except OSError as e:
        raise RegistroIlegivel(f"registro de publicação ilegível ou por link ({type(e).__name__}) (M4.1)") from None
    lidos = set()
    for linha in linhas:
        try:
            r = json.loads(linha)
            lidos.add((r["sha"], r["contexto"], r["sha256"], r["comentario"]))
        except (ValueError, KeyError, TypeError):
            continue
    return lidos


def registrar(pasta, sha, contexto, sha256, comentario):
    """Acrescenta a publicação ao registro da pasta de controle, sem seguir link; falha: Recusa (M4.1)."""
    linha = json.dumps({"sha": sha, "contexto": contexto, "sha256": sha256, "comentario": comentario}) + "\n"
    try:
        with open(os.open(pasta / REGISTRO, os.O_WRONLY | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW, 0o644), "a",
                  encoding="utf-8") as f:
            f.write(linha)
    except OSError as e:
        raise Recusa(f"registro de publicação não gravado ({type(e).__name__}) (M4.1)") from None


def chamada(args):
    """O nome da chamada na mensagem de erro: `gh api <método> <rota>` com rota `repos/`; sem ela, os dois primeiros argumentos."""
    rota = next((a for a in args if a.startswith("repos/")), None) if args[0] == "api" else None
    return f"gh api {'POST' if 'POST' in args else 'GET'} {rota}" if rota else f"gh {' '.join(args[:2])}"


def gh(raiz, args, corpo=None):
    """O JSON da saída de `gh <args>`, com `corpo` em JSON na entrada (`--input -`); falha, sem `gh` ou ilegível: Recusa, e
    `NaoAchado` no HTTP 404."""
    try:
        r = subprocess.run(["gh", *args], cwd=raiz, capture_output=True, text=True, timeout=60,
                           input="" if corpo is None else json.dumps(corpo))
        if r.returncode:
            erro = NaoAchado if "(HTTP 404)" in r.stderr else Recusa
            raise erro(f"{chamada(args)} saiu com {r.returncode}: {r.stderr.strip()[:200]}")
        return json.loads(r.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired) as e:
        raise Recusa(f"{chamada(args)} sem resposta legível ({type(e).__name__})") from None


def reler(raiz, args):
    """O `gh` da releitura no `publicar`, só dela: no 404, o servidor pode ainda não mostrar o comentário recém-criado, e a leitura
    se repete depois de cada espera de `ESPERAS`. Outro erro, ou o 404 depois da última: Recusa. Nas outras leituras o 404 pode ser
    comentário apagado, e no POST repetir duplica: por isso a espera não mora no `gh`."""
    for espera in ESPERAS:
        try:
            return gh(raiz, args)
        except NaoAchado:
            time.sleep(espera)
    try:
        return gh(raiz, args)
    except NaoAchado as e:
        raise Recusa(f"{e}; {len(ESPERAS) + 1} leituras em {sum(ESPERAS)} s; rode o mesmo comando de novo, o comentário será "
                     "aproveitado") from None


def repositorio_do_remoto(raiz):
    """(host, dono, repo) do `origin` da cópia, em minúsculas; sem `origin` ou URL fora das formas https e ssh: Recusa (M18.1)."""
    url = git_lido(raiz, "remote", "get-url", "origin")[1]  # sem GIT_* herdado (G2 R4); sem `git` ou sem `origin`: vazia
    m = REMOTO.fullmatch(url.strip())
    if m is None:
        raise Recusa("o `origin` da cópia não é um repositório lido (https ou ssh); publicar pede o remoto do PR (M18.1)")
    return tuple(x.lower() for x in m.groups())


def pr_aberto(raiz, branch, sha, nenhum=False, aceito=None):
    """O PR aberto da `branch` (nome exato) cujo head é `sha`, no repositório do `origin` da cópia e com a branch nele (M18.1:
    `GH_REPO` ou outro remoto não desviam o publicar); outro head, outro repositório, nenhum ou mais de um: Recusa. Com
    `nenhum`, a branch sem PR aberto devolve None (o `pr` antes do PR: nenhum parecer publicado). Com `aceito` (só o `publicar`,
    PR-3a do B1), o head diferente de `sha` passa se `aceito(head)` for verdadeiro; a leitura não o passa e exige o head igual.
    O PR devolvido traz em `repositorio` a tupla conferida, a que os POST usam (M18.1 A2, G2 R3)."""
    prs = gh(raiz, ["pr", "list", "--head", branch, "--state", "open", "--json",
                    "number,headRefName,headRefOid,url,isCrossRepository"])
    prs = [p for p in prs if isinstance(p, dict) and p.get("headRefName") == branch] if isinstance(prs, list) else []
    if nenhum and not prs:
        return None
    if len(prs) != 1:
        raise Recusa(f"{len(prs)} PR aberto(s) da branch {branch}; publicar pede um só")
    if prs[0].get("headRefOid") != sha:
        if aceito is None or not aceito(prs[0].get("headRefOid")):
            raise Recusa(f"o commit {sha[:7]} não é o head do PR #{prs[0].get('number')} ({str(prs[0].get('headRefOid'))[:7]})")
    if prs[0].get("isCrossRepository") is not False:
        raise Recusa(f"o PR #{prs[0].get('number')} vem de outro repositório; publicar pede a branch no repositório do PR (M18.1)")
    m, repo = URL_DO_PR.fullmatch(str(prs[0].get("url"))), repositorio_do_remoto(raiz)
    if not m or tuple(x.lower() for x in m.groups()) != repo:
        raise Recusa(f"o PR #{prs[0].get('number')} ({prs[0].get('url')}) não é do repositório do `origin` da cópia (M18.1)")
    return prs[0] | {"repositorio": repo}


def gravar_status(raiz, repo, sha, contexto, estado, texto, url=None):
    """O status no `sha` do repositório `repo` (host, dono, nome), a tupla conferida do `pr_aberto`; nunca o `{owner}/{repo}`
    que o `gh` resolve pelo diretório ou pelo `GH_REPO` (M18.1 A2)."""
    corpo = {"state": estado, "context": contexto, "description": texto} | ({"target_url": url} if url else {})
    return gh(raiz, ["api", "--hostname", repo[0], "-X", "POST", f"repos/{repo[1]}/{repo[2]}/statuses/{sha}", "--input", "-"],
              corpo)


def agregado(raiz, sha, exigidos):
    """(estado, descrição): `success` só com o status mais novo de cada contexto exigido, da conta aceita (M1.4), em `success` e
    com a descrição do `publicar`; senão `pending` com o que falta (M13.1). Lê todas as páginas pela leitura única do `ler`
    (`statuses_de`, no repositório do `origin`; M18.1, M19.1)."""
    contas, lista, faltam = contas_aceitas(raiz), statuses_de(raiz, repositorio_do_remoto(raiz), sha), []
    for tipo in exigidos:
        dela = [s for s in lista if s.get("context") == CONTEXTOS[tipo]
                and login(s.get("creator")) in contas]  # filtro antes do mais novo (M1.2)
        if not dela or dela[0].get("state") != "success" or not DESCRICAO_APROVADA.match(dela[0].get("description") or ""):
            faltam.append(CONTEXTOS[tipo])
    return ("pending", f"faltam: {', '.join(faltam)}"[:TETO_DA_DESCRICAO]) if faltam else ("success", "todos os exigidos")


def frontmatter(texto):
    """Os campos `chave: valor` do bloco entre a primeira linha `---` e a seguinte; sem o bloco, {}. O branco nas pontas do valor e
    das linhas `---` não conta, como no `ler_frontmatter` do forge-check, que confere o parecer antes de publicar (E1.4222)."""
    linhas = ["---" if x.strip() == "---" else x for x in normalizar(texto).split("\n")]
    if linhas[0] != "---" or "---" not in linhas[1:]:
        return {}
    return {c: v.strip() for c, v in (x.split(": ", 1) for x in linhas[1:linhas.index("---", 1)] if ": " in x)}


def conferir(raiz, repo, pr, pedido, tipo, status, contas, registro):
    """(veredito, url) do status registrado pelo `publicar` (M4.1) cujo comentário está íntegro no PR do head; (None, motivo) se
    não vale. Nunca segue o `target_url`: só o id dele vai à API do repositório conferido (M6.1). Erro do `gh`: Recusa (M19.1)."""
    return conferido(raiz, repo, pr, pedido, tipo, status, contas, registro)[:2]


def conferido(raiz, repo, pr, pedido, tipo, status, contas, registro):
    """Como `conferir`, com o corpo do comentário no 3.º item: o do sha256 conferido (M5.1), nunca o do `target_url`; None se não vale."""
    d = DESCRICAO.fullmatch(status.get("description") or "")
    u = URL_DO_COMENTARIO.fullmatch(status.get("target_url") or "")
    if not d or ESTADOS[d[1]] != status.get("state"):
        return None, "descrição fora da forma do publicar ou veredito diferente do estado (M7.1, M8.1)", None
    if not u or tuple(x.lower() for x in u.groups()[:3]) != repo or int(u[4]) != pr["number"]:
        return None, "target_url fora de um comentário do PR do head (M6.1)", None
    if (pr["headRefOid"], CONTEXTOS[tipo], d[2], int(u[5])) not in registro:
        return None, "status sem registro do `publicar` na pasta de controle (M4.1)", None
    c = gh(raiz, ["api", "--hostname", repo[0], f"repos/{repo[1]}/{repo[2]}/issues/comments/{u[5]}"])
    if not isinstance(c, dict) or c.get("html_url") != u[0] or login(c.get("user")) not in contas:
        return None, "comentário de outro PR ou de conta fora da lista (M5.2, M6.1)", None
    if hashlib.sha256(normalizar(str(c.get("body"))).encode()).hexdigest() != d[2]:
        return None, "comentário editado depois do status (M5.1)", None
    f = frontmatter(str(c.get("body")))
    if (f.get("commit"), f.get("branch"), f.get("pedido"), f.get("tipo"), f.get("parecer")) != (
            pr["headRefOid"], pr["headRefName"], pedido, tipo, d[1]):
        return None, "commit, branch, pedido, tipo ou veredito do texto diferente do status (M8.1)", None
    return d[1], u[0], str(c.get("body"))


def ler(raiz, branch, sha, pedido):
    """G2.2, a leitura (ADR 0019, seção 3): {tipo: (veredito, url) ou (None, motivo)} do status mais novo de cada contexto da
    lista, entre os da conta aceita (o filtro vem antes do mais novo; M1.1, M1.2, M1.4, M2.1), no `sha` head do PR aberto da
    `branch`, só com o registro do `publicar` (M4.1). Contexto sem status da conta fica de fora. Todas as páginas; resposta
    ilegível ou fora do contrato: Recusa (M19.1)."""
    contas, registro = contas_aceitas(raiz), publicados(raiz)
    repo, pr = repositorio_do_remoto(raiz), pr_aberto(raiz, branch, sha)
    lista, lidos = statuses_de(raiz, repo, sha), {}
    try:
        for tipo, contexto in CONTEXTOS.items():
            dela = [s for s in lista if s.get("context") == contexto and login(s.get("creator")) in contas]
            if dela:
                lidos[tipo] = conferir(raiz, repo, pr, pedido, tipo, dela[0], contas, registro)
    except (KeyError, TypeError, AttributeError, ValueError) as e:  # como o `publicar`
        raise Recusa(f"resposta do gh fora do contrato ({type(e).__name__}) (M19.1)") from None
    return lidos


def statuses_de(raiz, repo, sha):
    """Os statuses do `sha`, todas as páginas, o mais novo primeiro; resposta ilegível: Recusa (M19.1)."""
    paginas = gh(raiz, ["api", "--hostname", repo[0], "--paginate", "--slurp", f"repos/{repo[1]}/{repo[2]}/commits/{sha}/statuses"])
    if not isinstance(paginas, list) or not all(isinstance(p, list) for p in paginas):
        raise Recusa(f"statuses de {sha[:7]} ilegíveis (M19.1)")
    return [s for p in paginas for s in p if isinstance(s, dict)]


def quando(status):
    """(created_at, id) do status: a ordem entre os commits do PR; sem os dois, fora do contrato."""
    if not isinstance(status["created_at"], str) or type(status["id"]) is not int:
        raise TypeError("status sem created_at ou id")
    return status["created_at"], status["id"]


def ancestral(raiz, origem, head):
    """`origem` é ancestral de `head` na cópia (C0-2); commit ausente ou `git` sem resposta: Recusa."""
    try:
        rc = subprocess.run(["git", "merge-base", "--is-ancestor", origem, head], cwd=raiz, capture_output=True,
                            timeout=30).returncode
    except (OSError, subprocess.TimeoutExpired):
        rc = 128
    if rc not in (0, 1):
        raise Recusa(f"o commit {origem[:7]} ou {head[:7]} não está na cópia; a origem não se confere (C0-2)")
    return rc == 0


def tem_status(registrada, statuses):
    """A linha (sha, contexto, sha256, comentário) do registro tem o status do `publicar` entre os `statuses` do commit dela."""
    _, contexto, sha256, comentario = registrada
    for s in statuses:
        d = DESCRICAO.fullmatch(s.get("description") or "")
        u = URL_DO_COMENTARIO.fullmatch(s.get("target_url") or "")
        if s.get("context") == contexto and d and d[2] == sha256 and u and int(u[5]) == comentario:
            return True
    return False


def confirmado_no_github(raiz, selo):
    """E900.1902: uma linha do registro com o `selo` (sha, contexto, sha256) é a do status mais novo do contexto, da conta aceita
    (filtro antes do mais novo; M1.2, M1.4), no commit dela. Senão, ou sem resposta do GitHub que se leia: False, e o stderr diz."""
    try:
        contas, linhas = contas_aceitas(raiz), [r for r in publicados(raiz) if r[:3] == selo]
        dela = [s for s in statuses_de(raiz, repositorio_do_remoto(raiz), selo[0])
                if s.get("context") == selo[1] and login(s.get("creator")) in contas]
        if any(tem_status(linha, dela[:1]) for linha in linhas):
            return True
    except (Recusa, TypeError, AttributeError, ValueError, RecursionError) as e:  # os dois últimos: número ou aninhamento sem fim
        return recusar_por_erro(selo, e)
    causa = "o status mais novo no GitHub é o de outra publicação" if dela else "o GitHub respondeu e não tem o status dela"
    return nao_confirmado(selo, causa, "publique de novo o parecer deste commit com `forge-check parecer publicar`")


def recusar_por_erro(selo, erro):
    """O `nao_confirmado` do `erro` da leitura, com a causa e a correção dele (`CORRECOES`)."""
    motivo = "".join(c if c.isprintable() else " " for c in str(erro))  # o texto do `gh` não imita outra linha
    causa, correcao = next((causa, correcao) for forma, causa, correcao in CORRECOES if forma.search(motivo))
    return nao_confirmado(selo, f"{causa} ({motivo})", correcao)


def nao_confirmado(selo, causa, correcao):
    """False, com a causa e a correção no stderr (E900.2078)."""
    print(f"parecer: {selo[1]} de {selo[0][:7]}: publicação não confirmada, {causa}; Corrigir: {correcao}", file=sys.stderr)
    return False


def vigentes(raiz, pr, head, pedido):
    """C2a (herança na leitura, ADR 0019 emendada): {tipo: (veredito, url, origem, sha256, corpo, anterior) ou (None, motivo,
    origem, None, None, None)} do status mais novo de cada contexto (o sha256 é o da descrição, conferido contra o comentário;
    M15.1), das contas aceitas, entre os commits do PR aberto `pr` cujo head é `head`. `corpo` é o texto do comentário do sha256
    conferido (M5.1, nunca o do `target_url`) e `anterior`, o da rodada anterior (`rodada_anterior`): o `pr` os confere com a mesma
    `pendencias_do_texto` do arquivo (D-A). C0-1: o índice é o status;
    o `failure` mais novo barra; comentário sumido ou que não confere não volta a um anterior; comentário apontado por mais de
    um status do contexto não vale (A1, `repetido`). C0-2: a origem é ancestral do
    head e está entre os commits do PR; o domínio da origem ao head fica com quem lê (C2b). Linha do registro (M4.1) de um
    commit do PR sem o status correspondente: Recusa (CONTROLE-RUN-GRAFIA). Erro ou resposta fora do contrato: Recusa."""
    contas, registro, repo = contas_aceitas(raiz), publicados(raiz), repositorio_do_remoto(raiz)
    try:
        p = gh(raiz, ["pr", "view", str(int(pr)), "--json", "number,headRefName,url,commits"])
        aberto = pr_aberto(raiz, p["headRefName"], head)
        if (aberto["number"], aberto["url"]) != (p["number"], p["url"]):
            raise Recusa(f"o PR #{pr} não é o PR aberto da branch {p['headRefName']} com o head {head[:7]}")
        commits = [c["oid"] for c in p["commits"]]
        if not all(re.fullmatch(r"[0-9a-f]{40}", c) for c in commits) or head not in commits:
            raise ValueError("commits do PR fora da forma ou sem o head")
        do_pr = {c: [s for s in statuses_de(raiz, repo, c) if login(s.get("creator")) in contas] for c in commits}
        for linha in registro:
            if linha[0] in do_pr and linha[1] in CONTEXTOS.values() and not tem_status(linha, do_pr[linha[0]]):
                raise Recusa(f"registro de {linha[0][:7]} {linha[1]} sem o status no GitHub (CONTROLE-RUN-GRAFIA)")
        lidos = {}
        for tipo, contexto in CONTEXTOS.items():
            dela = sorted(((quando(s), c, s) for c, lista in do_pr.items() for s in lista if s.get("context") == contexto),
                          key=lambda x: x[0], reverse=True)
            if dela:
                _, origem, s = dela[0]
                lido = (conferido(raiz, repo, aberto | {"headRefOid": origem}, pedido, tipo, s, contas, registro)
                        if ancestral(raiz, origem, head) else (None, "origem do status fora da história do head (C0-2)", None))
                if repetido(s, dela):  # A1 (v049 E1.2682): o status antigo regravado não vale, nem com o registro dele
                    lido = (None, "comentário apontado por mais de um status do contexto (A1, v049 E1.2682)", None)
                lidos[tipo] = (*lido[:2], origem, DESCRICAO.fullmatch(s["description"])[2] if lido[0] else None, lido[2],  # M15.1
                               rodada_anterior(raiz, repo, aberto, pedido, tipo, dela, contas, registro) if lido[0] else None)
    except (KeyError, TypeError, AttributeError, ValueError) as e:
        raise Recusa(f"leitura do PR: resposta do gh fora do contrato ({type(e).__name__}) (M19.1)") from None
    return lidos


def repetido(status, dela):
    """A1 (v049 E1.2682): o comentário do `status` é apontado por mais de um status de `dela` (os do contexto, das contas aceitas,
    entre os commits do PR). O `publicar` cria um comentário por status, então cada comentário vale para um status só: o status
    antigo regravado igual depois de um `failure` não esconde o reprovado. Mesma regra da `conferir_publicacao` da catraca."""
    u = URL_DO_COMENTARIO.fullmatch(str(status.get("target_url")))  # sem target_url, "None" não casa
    alvos = {s.get("id"): int(v[5]) for _, _, s in dela if (v := URL_DO_COMENTARIO.fullmatch(str(s.get("target_url"))))}
    return bool(u) and list(alvos.values()).count(int(u[5])) > 1  # por id do status: o mesmo status lido duas vezes é um só


def rodada_anterior(raiz, repo, aberto, pedido, tipo, dela, contas, registro):
    """G1.2 no status (D-A): o corpo conferido (M5.1) do status mais novo do contexto num commit do PR diferente do da origem do
    vigente (`dela[0]`), ou None; o que não confere fica de fora, como a versão de outra branch no arquivo (`parecer_anterior`)."""
    for _, origem, s in dela[1:]:
        if origem != dela[0][1] and (lido := conferido(raiz, repo, aberto | {"headRefOid": origem}, pedido, tipo, s, contas,
                                                       registro))[0]:
            return lido[2]
    return None


def config_do_ambiente():
    """As `GIT_CONFIG_*` de quem chama; as outras `GIT_*` herdadas (a `GIT_DIR`, por exemplo) trocariam a cópia lida."""
    return {k: v for k, v in os.environ.items() if k.startswith("GIT_CONFIG_")}


def proxy_do_ambiente(raiz, env):
    """E900.1179: os pares (chave, valor) de `PROXY_DO_AMBIENTE` que quem chama pôs em `GIT_CONFIG_COUNT` ou `GIT_CONFIG_PARAMETERS`
    (o `git -c`), sem `include`. O git os lê, com a cópia (`--git-dir`) e os arquivos do usuário fora desta leitura."""
    do_git = config_do_ambiente()
    saida = subprocess.run(["git", f"--git-dir={os.devnull}", "config", "--no-includes", "-z", "--get-regexp", PROXY_DO_AMBIENTE],
                           cwd=raiz, capture_output=True, text=True, timeout=30,
                           env=env | do_git | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}).stdout
    return [par.partition("\n")[::2] for par in saida.split("\0")[:-1]]  # cada par termina em NUL


def config_repassada(raiz, env):
    """As chaves `credential.*`, `safe.directory` e, da `http.*`, só o proxy e a autoridade do TLS (E1.4219) da config de sistema e da
    global, em `GIT_CONFIG_KEY_<n>` (escopo de comando, que vale para o `safe.directory`): seguem lidas pelo `git_lido`, e o
    `insteadOf` e o `include` delas ficam fora (A1 da segurança e do review de E1.721; lista positiva, AR-3). O `credential.helper`
    vazio, o primeiro par, zera os da config da cópia, lida antes, e mantém os do usuário, lidos depois (E1.3504). Para cada
    ajudante deles, por nome, o apelido `credential-<nome>` vale `!false`: sem o programa instalado, o git usaria o da cópia. O
    proxy do ambiente (`proxy_do_ambiente`) entra depois e vence o dos arquivos, como no git."""
    pares = [("credential.helper", "")]
    for escopo in ("--system", "--global"):
        saida = subprocess.run(["git", "config", escopo, "--no-includes", "-z", "--get-regexp",
                                r"^(credential\..*|safe\.directory|http\.(.*\.)?(proxy.*|sslca(info|path)))$"],
                               cwd=raiz, capture_output=True, text=True, timeout=30, env=env).stdout
        pares += [item.partition("\n")[::2] for item in saida.split("\0") if item]
    pares += proxy_do_ambiente(raiz, env)
    for ajudante in [v for chave, v in pares if chave.endswith(".helper") and v[:1] not in ("", "!", "/")]:
        try:
            nome = shlex.split(f"credential-{ajudante}")[0]  # o git passa `git credential-<valor>` ao shell
        except ValueError:  # aspa aberta: o shell também recusa, e nada roda
            continue
        pares.append((f"alias.{nome}.command", "!false"))
        if re.fullmatch("[A-Za-z0-9-]+", nome):  # com outro caractere, a chave é inválida e derruba toda leitura
            pares.append((f"alias.{nome}", "!false"))
    return {"GIT_CONFIG_COUNT": str(len(pares)),
            **{f"GIT_CONFIG_{nome}_{i}": v for i, par in enumerate(pares) for nome, v in zip(("KEY", "VALUE"), par)}}


def git_lido(raiz, *args, prazo=30):
    """(código, stdout) do `git` na cópia, sem as variáveis GIT_* herdadas nem hooks, fsmonitor e `ext::` da cópia (o hook
    parecer roda fora do sandbox; A3 do #947, como `bin/forge-adotar`), nem a config global e de sistema do usuário (um
    `url.<x>.insteadOf` nelas desviaria o `origin` lido; E1.721), salvo as chaves de `config_repassada`, nem os filtros e o
    `textconv` da config da cópia (zerados pelo nome; o `textconv` vazio é erro, não programa; E1.801), nem os apelidos (`!false`) e
    os ganchos (evento vazio) dela, zerados do mesmo modo, nem os programas que ela aponta para a rede: só o `ls-remote` e o
    `fetch` falam com o remoto, por https, ssh ou arquivo, sem busca preguiçosa do clone parcial nem pergunta no terminal
    (E1.3504), com o http e o proxy do `http_do_usuario` (E1.4219; se falha, o stderr diz as chaves trocadas); sem `git`, sem
    resposta ou sem a leitura desses nomes: (128, "")."""
    trocadas = []
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        env |= config_repassada(raiz, env) | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "FORGE_GIT_VAZIO": "",
                                              "FORGE_GIT_APELIDO": "!false",  # o git trata `false` sem o `!` como subcomando
                                              "GIT_ALLOW_PROTOCOL": "https:ssh:file" if args[0] in OPCOES_DE_REDE else "none",
                                              "GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0"}
        filtros = subprocess.run(["git", *SEM_CONFIG_DA_COPIA, "config", "-z", "--name-only", "--get-regexp", PROGRAMAS_DA_COPIA],
                                 cwd=raiz, capture_output=True, timeout=30,
                                 env=env | {"LC_ALL": "C"})  # num locale UTF-8, o `.` não casa o byte solto, e o nome escaparia
        if filtros.returncode > 1:  # 1: nenhuma chave
            return 128, ""
        zerados = [b"--config-env=" + nome + (b"=FORGE_GIT_APELIDO" if nome.startswith(b"alias.") else b"=FORGE_GIT_VAZIO")
                   for nome in filtros.stdout.split(b"\0") if nome]  # em bytes: decodificar pode trocar o nome
        if args[0] in OPCOES_DE_REDE:
            lidas = por_escopo(raiz, SEM_CONFIG_DA_COPIA, HTTP_E_PROXY, env, 30)
            if lidas is None:
                return 128, ""
            http = http_do_usuario(raiz, SEM_CONFIG_DA_COPIA, args, env, 30, *lidas[:2])
            opcoes, valores = por_ambiente(http)
            zerados, env, trocadas = zerados + opcoes, env | valores, nomes_trocados([], http)
        args = (args[0], *OPCOES_DE_REDE.get(args[0], ()), *args[1:])
        r = subprocess.run(["git", *SEM_CONFIG_DA_COPIA, *zerados, *args], cwd=raiz, capture_output=True, text=True, timeout=prazo,
                           env=env)
    except (OSError, subprocess.TimeoutExpired):
        return 128, ""
    if r.returncode and trocadas:
        print(aviso_de_rede(args[0], trocadas), file=sys.stderr)
    return r.returncode, r.stdout


def por_escopo(raiz, neutro, padrao, env, prazo):
    """([(chave, valor)] do usuário e do ambiente, [(chave, valor)] da cópia, {chave: valor que vale}) das chaves de `padrao`, em
    bytes; None se a config não se lê."""
    r = subprocess.run(["git", "-C", str(raiz), *neutro, "config", "-z", "--show-scope", "--get-regexp", padrao],
                       capture_output=True, env=env | {"LC_ALL": "C"}, timeout=prazo, stdin=subprocess.DEVNULL)
    if r.returncode not in (0, 1):  # 1: nenhuma chave
        return None
    campos, usuario, copia, efetiva = r.stdout.split(b"\0"), [], [], {}
    for escopo, item in zip(campos[::2], campos[1::2]):
        chave, com_valor, valor = item.partition(b"\n")
        valor = valor if com_valor else b"true"  # a chave sem `=`: para o git, a booleana ligada; a vazia é outra coisa
        (usuario if escopo in (b"system", b"global", b"command") else copia).append((chave, valor))
        efetiva[chave] = valor  # na ordem do git: a última leitura vale
    return usuario, copia, efetiva


def endereco_do_origin(copia):
    """O repositório do `origin` pela config da `copia`, na forma de `comparavel`."""
    return comparavel(copia, git_lido(copia, "remote", "get-url", "origin")[1].strip())


def endereco_com_o_ambiente(copia, env):
    """O repositório do `origin` com as `GIT_CONFIG_*` de quem chama, que o `ls-remote` da gravação também lê: um `insteadOf` ou um
    `remote.origin.url` delas o troca. A config do usuário e a do sistema ficam de fora, e com elas o `safe.directory`: o `*` o repõe
    só nesta leitura, que não roda programa nem usa a rede."""
    do_git = config_do_ambiente()
    lido = subprocess.run(["git", "-C", copia, *SEM_CONFIG_DA_COPIA, "-c", "safe.directory=*", "remote", "get-url", "origin"],
                          capture_output=True, text=True, errors="surrogateescape", timeout=30, stdin=subprocess.DEVNULL,
                          env=env | do_git | {"GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"})
    return comparavel(copia, lido.stdout.strip())


def comparavel(copia, url):
    """A `url` lida na `copia`, comparável com a de outra: (host, dono, repo) nas formas de `REMOTO` (https e ssh dão o mesmo), a
    pasta real no `origin` local (o relativo parte da cópia) ou o texto; sem `origin`, vazio."""
    pasta = os.path.join(copia, url)
    return repositorio_da_url(url) or (os.path.realpath(pasta) if url and os.path.isdir(pasta) else url)


def repositorio_da_url(url):
    """(host, dono, repo) em minúsculas, ou None fora das formas de `REMOTO`."""
    m = REMOTO.fullmatch(url)
    return tuple(x.lower() for x in m.groups()) if m else None


def desvio_do_origin(copias, principal, forge):
    """E900.1362: [(cópia, por que o `origin` dela não serve de prova do envio)]; vazia, todas falam com o repositório do projeto. A
    config da cópia (também por `include`) não troca endereço: `url.*.insteadOf` só vale na do usuário e, nas `GIT_CONFIG_*` do
    ambiente, se leva ao mesmo repositório (E900.1379). No Forge, o `origin` é o `repository` do manifesto do plugin que
    roda; no projeto, o da cópia `principal`. O endereço lido não sai na mensagem: pode trazer senha."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    if forge:
        url = json.loads((Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["repository"]
        certo, correcao = repositorio_da_url(url), f"git remote set-url origin {url}"
    else:
        certo, correcao = endereco_do_origin(principal), "copie o endereço do origin da cópia principal do projeto (git remote set-url origin)"
    desvios = []
    for copia in dict.fromkeys(str(c) for c in copias if c):
        try:
            lidas = por_escopo(copia, SEM_CONFIG_DA_COPIA, TROCA_DE_ENDERECO, env, 30)
            do_ambiente = endereco_com_o_ambiente(copia, env)
        except (OSError, subprocess.TimeoutExpired):
            lidas = None
        if lidas is None or lidas[1]:
            desvios.append((copia, "a config desta cópia troca o endereço dos remotos (url.*.insteadOf) ou não se lê; nada gravado. "
                            "Corrigir: ache a chave (git config --show-origin --get-regexp insteadof), tire-a da cópia e, se precisa "
                            "dela, grave-a na sua (git config --global)"))
        elif endereco_do_origin(copia) != certo:
            desvios.append((copia, f"o endereço desta cópia não é o do projeto; nada gravado. Corrigir: {correcao}"))
        elif do_ambiente != certo:
            desvios.append((copia, "as variáveis GIT_CONFIG_* do ambiente levam o origin desta cópia a outro repositório; nada gravado. "
                            "Corrigir: tire delas o url.*.insteadOf ou o remote.origin.url (veja com git config --show-origin "
                            "--get-regexp '^(url|remote)[.]') e confira de novo"))
    return desvios


def por_ambiente(pares):
    """(opções `--config-env`, variáveis) dos `pares` (chave, valor): o valor fica fora do argv."""
    return ([b"--config-env=%b=FORGE_GIT_REDE_%d" % (chave, i) for i, (chave, _) in enumerate(pares)],
            {f"FORGE_GIT_REDE_{i}": valor for i, (_, valor) in enumerate(pares)})


def http_do_usuario(raiz, neutro, args, env, prazo, usuario, copia):
    """E1.4219, o ponto comum da leitura de rede: os pares (chave, valor) que fazem cada `http.*` e `remote.<nome>.proxy*` da cópia
    valer o que o usuário definiu para o endereço do remoto ou, sem isso, o ambiente (proxy) ou o padrão do git, e que desligam cada
    gancho que a cópia cita. Ficam a chave que só restringe (`HTTP_SO_RESTRINGE`) e o `extraheader`, onde o checkout do CI grava a
    credencial dele."""
    pares = [(evento, b"") for evento in dict.fromkeys(c.rpartition(b".")[0] + b".event" for c, _ in copia if c.startswith(b"hook."))]
    chaves = [(c, nome) for c, valor in dict(copia).items() if c.endswith((b".proxy", b".proxyauthmethod")) or c.startswith(b"http.")
              if (nome := c.rpartition(b".")[2]) != b"extraheader" and valor.lower() not in HTTP_SO_RESTRINGE.get(nome, ())]
    if not chaves:
        return pares
    rodar = {"capture_output": True, "timeout": prazo, "stdin": subprocess.DEVNULL}
    remoto = next((a for a in args[1:] if not a.startswith("-")), "origin")
    endereco = subprocess.run(["git", "-C", str(raiz), *neutro, "ls-remote", "--get-url", remoto], env=env, **rodar).stdout.strip()
    do_http = [(c, valor) for c, valor in usuario if c.startswith(b"http.")]
    so_dele = env | {
        "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_COUNT": str(len(do_http)),
        **{f"GIT_CONFIG_{n}_{i}": v for i, par in enumerate(do_http) for n, v in zip(("KEY", "VALUE"), par)}}
    # o git escolhe, entre as chaves do usuário, a que vale para o endereço; o `--git-dir` deixa a cópia fora
    lido = subprocess.run(["git", f"--git-dir={os.devnull}", "config", "-z", "--get-urlmatch", "http", endereco], env=so_dele, **rodar)
    valem = {c.rpartition(b".")[2]: valor for c, _, valor in (i.partition(b"\n") for i in lido.stdout.split(b"\0")[:-1])}
    nomes = ("https_proxy", "HTTPS_PROXY") if endereco.startswith(b"https:") else ("http_proxy",)  # os que o git lê, na ordem dele
    do_ambiente = next((env[n] for n in (*nomes, "all_proxy", "ALL_PROXY") if n in env), "")
    valem = HTTP_PADRAO | {b"proxy": os.fsencode(do_ambiente)} | valem
    do_remoto = {c: valor for c, valor in usuario if c.startswith(b"remote.")}
    for chave, nome in chaves:
        if nome == b"curloptresolve":  # lista: o vazio apaga o que veio antes
            pares += [(chave, b""), *((chave, valor) for c, valor in do_http if c.endswith(b".curloptresolve"))]
        else:
            pares.append((chave, do_remoto.get(chave, valem.get(nome, b""))))
    return pares


def rede_do_usuario(raiz, neutro, opcoes, args, env, prazo):
    """E900.61: (opções globais, argumentos, ambiente, nomes das chaves trocadas) do comando de rede do `git()` do forge-check; as
    opções são None se a config não se lê (não rode). A rede é a do usuário e a do ambiente: cada chave de `PROGRAMAS_DE_REDE` da cópia
    (escopo local ou worktree) vale o que o usuário definiu ou, sem isso, o padrão do git (http, proxy e ganchos: `http_do_usuario`);
    `url.*` fica como está.
    Ao contrário do `git_lido`, mantém a config global e as `GIT_CONFIG_*`. O valor vai por `--config-env`, o último escopo lido e fora
    do argv; em bytes, porque decodificar pode trocar o nome. O ajudante de credencial vazio apaga também os do usuário, repostos em
    seguida. Os nomes são para o aviso (`nomes_trocados`), sem as chaves de protocolo (`protocolos_de_rede`)."""
    lidas = por_escopo(raiz, neutro, PROGRAMAS_DE_REDE, env, prazo)
    if lidas is None:
        return None, args, env, []
    usuario, copia, efetiva = lidas
    padrao = {b"core.sshcommand": b"ssh", b"core.alternaterefscommand": b"true",  # `true` não anuncia nenhum ref
              b"core.askpass": os.fsencode(env.get("SSH_ASKPASS", ""))}  # o que o git usa sem a chave
    chaves = [c for c in dict(copia) if c.startswith((b"core.", b"alias.", b"credential.")) or c.endswith(b".uploadpack")]
    pares = [(c, dict(usuario).get(c, padrao.get(c, b"!false"))) for c in chaves if c.startswith((b"core.", b"alias."))]
    if any(c.startswith(b"credential.") for c in chaves):
        pares += [(b"credential.helper", b""), *(p for p in usuario if p[0].startswith(b"credential."))]
    do_comando = OPCOES_DE_REDE[args[0]][0 if any(c.startswith(b"remote.") for c in chaves) else 1:]
    http = http_do_usuario(raiz, neutro, args, env, prazo, usuario, copia)
    pares += http
    protocolos, segue_desvio = protocolos_de_rede(dict(usuario), efetiva)
    if not segue_desvio:  # cada chave pelo nome: a de uma URL vence a geral
        pares += [(c, b"false") for c in (b"http.followredirects", *efetiva) if c.endswith(b".followredirects")]
    da_rede, valores = por_ambiente(pares)
    env = env | {"GIT_ALLOW_PROTOCOL": protocolos, "GIT_NO_LAZY_FETCH": "1"} | valores
    return [*opcoes, *da_rede], (args[0], *do_comando, *args[1:]), env, nomes_trocados(chaves, http)


def nomes_trocados(chaves, http):
    """Os nomes, para o `aviso_de_rede`, das `chaves` e dos pares `http`: só a parte fixa, porque a do meio pode trazer segredo, e sem
    os ganchos, os apelidos que a rede não chama nem as chaves de desvio."""
    chaves = chaves + [c for c, _ in http if not c.startswith(b"hook.") and not c.endswith(b".followredirects")]
    nomes = [re.sub(rb"[.].*[.]", b".(...).", c).decode("ascii", "backslashreplace") for c in chaves
             if not re.match(rb"alias[.](?!credential-|remote-)", c)]
    return list(dict.fromkeys(nomes))


def protocolos_de_rede(usuario, efetiva):
    """E900.101: (a lista do `GIT_ALLOW_PROTOCOL`, se o comando segue desvio http) pela política da config do usuário e da efetiva; vale
    a mais fechada, e a cópia só restringe. A lista faz o git ignorar `protocol.*`, então a política é lida aqui como ele a lê: a chave
    do protocolo vence a geral, `user` é só o endereço pedido, nunca o do desvio, e o valor que o git não conhece recusa."""
    politica = {p: {c.get(b"protocol.%b.allow" % p, c.get(b"protocol.allow", b"always")).lower() for c in (usuario, efetiva)}
                for p in (b"http", b"https", b"ssh", b"file")}
    lista = b":".join(p for p, valores in politica.items() if valores <= {b"always", b"user"})
    return lista or b"none", b"user" not in politica[b"http"] | politica[b"https"]


def aviso_de_rede(comando, nomes):
    """E900.61: a linha do comando de rede que falhou numa cópia que define as chaves `nomes`; nunca o valor."""
    return (f"forge-check: aviso: o git {comando} falhou sem usar o que a config desta cópia define ({', '.join(nomes)}); se você "
            "precisa disso, grave a chave na sua config (git config --global; para uma pasta só, um includeIf nela) e tire-a da cópia")


def tem_commit(raiz, sha):
    """O commit `sha` está na cópia."""
    return git_lido(raiz, "cat-file", "-e", f"{sha}^{{commit}}")[0] == 0


def lista_fechada(raiz):
    """C2b (M20.1, transição por lista fechada): os números dos PRs que ainda valem pelo parecer em arquivo, lidos de
    `LISTA_FECHADA` (uma lista JSON de inteiros) na develop do `origin`, no commit que o `git ls-remote` lê (M10.1), nunca no head;
    sem `origin` configurado, no ref local; `origin` que não responde ou cuja config não se lê: Recusa (RQ2 da M10.2, E9 da ADR 0019);
    os objetos de `git replace` não valem (RQ1 da M10.2). Sem o arquivo, pelo `ls-tree`: None (dormente, o caminho de arquivo
    segue); entrada que não é arquivo comum ou que não se lê: Recusa (RQ3). Commit remoto fora da cópia: um
    `git fetch origin develop`; se segue fora, Recusa (falha fechada, M10.1). Conteúdo fora da forma: Recusa."""
    cod, saida = git_lido(raiz, "ls-remote", "origin", "refs/heads/develop")  # o padrão casa o fim do nome
    if cod and git_lido(raiz, "config", "--get-regexp", r"^remote\.origin\.")[0] != 1:  # 1: nenhuma chave, sem `origin`
        raise Recusa("o origin não respondeu ao git ls-remote ou a config dele não se lê; a lista fechada não se lê (M10.2). Rode "
                     "git ls-remote origin refs/heads/develop nesta cópia. Se ele falhar, corrija o que acusar (rede, credencial, "
                     "endereço; só https, ssh e arquivo valem); se for a chave ssh na sessão do agente, o sandbox pode escondê-la: "
                     "repita no seu terminal ou ponha o origin em https, com a credencial na config global do git. Se ele responder, a "
                     "causa é o que esta leitura ignora por segurança: as variáveis GIT_* (menos o proxy), o insteadOf da config global "
                     "e o core.sshCommand; grave no origin o endereço completo (git remote set-url origin <endereço>) e a chave ou o host "
                     "no ~/.ssh/config. Depois, repita o comando")
    remoto = [x.split("\t")[0] for x in saida.splitlines() if x.endswith("\trefs/heads/develop")]
    if remoto and not tem_commit(raiz, remoto[0]):
        git_lido(raiz, "fetch", "-q", "origin", "develop")  # uma vez; o resultado vale pelo commit, não pelo código
        if not tem_commit(raiz, remoto[0]):
            raise Recusa(f"o commit {remoto[0][:7]} da develop remota falta na cópia mesmo depois do git fetch origin develop; "
                         "a lista fechada não se lê (M10.1)")
    alvo = remoto[0] if remoto else "refs/remotes/origin/develop"
    if not tem_commit(raiz, alvo):  # com rede, o commit remoto já está na cópia (acima)
        return None  # sem `origin` ou sem a develop nele, e sem o ref local: dormente
    cod, entrada = git_lido(raiz, "ls-tree", "--full-tree", alvo, "--", LISTA_FECHADA)
    if cod == 0 and not entrada:
        return None
    if not re.fullmatch(rf"100644 blob (?:[0-9a-f]{{40}}|[0-9a-f]{{64}})\t{re.escape(LISTA_FECHADA)}\n", entrada):
        raise Recusa(f"{LISTA_FECHADA} na develop não é um arquivo comum ou o git ls-tree falhou; a lista fechada não se lê "
                     "(RQ3 da M10.2)")
    cod, texto = git_lido(raiz, "cat-file", "blob", f"{alvo}:{LISTA_FECHADA}")
    if cod:
        raise Recusa(f"{LISTA_FECHADA} existe na develop, mas o git cat-file não a lê; a lista fechada não se lê (RQ3 da M10.2)")
    try:
        numeros = json.loads(texto)
    except ValueError:
        numeros = None
    if not isinstance(numeros, list) or not all(type(n) is int for n in numeros):
        raise Recusa(f"{LISTA_FECHADA} fora da forma (uma lista JSON de números de PR) (M20.1)")
    return frozenset(numeros)


def de_outra_branch(raiz, repo, status, branch):
    """O `status` do `publicar` é de um parecer de outra branch, provado pelo comentário dele íntegro (o sha256 da descrição); o que
    não se prova conta como da mesma. Só o id do `target_url` vai à API (M6.1). Erro do `gh`: Recusa."""
    u = URL_DO_COMENTARIO.fullmatch(str(status.get("target_url")))
    if not u:
        return False
    c = gh(raiz, ["api", "--hostname", repo[0], f"repos/{repo[1]}/{repo[2]}/issues/comments/{u[5]}"])
    corpo = normalizar(str(c.get("body")))
    return hashlib.sha256(corpo.encode()).hexdigest() in str(status.get("description")) and frontmatter(corpo).get("branch", branch) != branch


def recusar_troca(raiz, repo, sha, tipo, veredito, branch):
    """E1.4197: Recusa aprovar o `sha` se um status do contexto do `tipo` nele, das contas aceitas e da mesma `branch`, não é de
    aprovação (o reprovado ou o que não se lê). Olha todas as versões, não só a mais nova, como o `veredito_trocado` do forge-check.
    O caminho é o commit novo, revisado de novo; aprovar o já aprovado segue aceito."""
    contas = contas_aceitas(raiz)
    for s in statuses_de(raiz, repo, sha):
        if s.get("context") != CONTEXTOS[tipo] or login(s.get("creator")) not in contas:
            continue
        antes = str(s.get("description")).split(" ")[0]
        if ESTADOS.get(antes) != "success" and not de_outra_branch(raiz, repo, s, branch):
            raise Recusa(f"o commit {sha[:7]} já tem {CONTEXTOS[tipo]} `{antes}` publicado ({s.get('target_url')}) e não recebe "
                         f"`{veredito}`: para aprovar, faça um commit novo e publique a nova revisão nele")


def conferir_historico(raiz):
    """E900.1904: Recusa aprovar de uma cópia cujo histórico mostrado pode diferir do gravado, pela regra `historico_trocado` do
    bin/forge-copia vizinho. O git dela roda sem as `GIT_*` herdadas, para ler esta cópia; a do enxerto recusa só por existir, como a
    regra já faz com a do espaço das trocas."""
    carregador = importlib.machinery.SourceFileLoader("forge_copia_do_publicar", str(Path(__file__).resolve().parent / "forge-copia"))
    regra = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    try:
        carregador.exec_module(regra)
    except OSError as e:
        raise Recusa(f"não li a regra do histórico em bin/forge-copia ({type(e).__name__}): atualize o Forge e publique de novo") from None
    sem_herdadas = [f"--unset={nome}" for nome in os.environ if nome.startswith("GIT_")]
    lido = ["/usr/bin/env", *sem_herdadas, "git", *SEM_CONFIG_DA_COPIA, "-C", str(raiz)]
    if "GIT_GRAFT_FILE" in os.environ or regra.historico_trocado(lido, str(raiz)):
        raise Recusa("a cópia tem objeto substituto ou enxerto, ou o git não conseguiu ler se tem: o que ela mostra pode não ser o que "
                     "está gravado. Veja `git replace -l`, o arquivo info/grafts do git dela e as variáveis GIT_REPLACE_REF_BASE e "
                     "GIT_GRAFT_FILE; tire as variáveis, crie outra cópia com forge-copia clone, refaça a revisão nela e publique de lá. "
                     "Em máquina sem /proc, essa leitura falha sempre: publique de outra que o tenha")


def conferir_copia(raiz):
    """E900.1817: Recusa aprovar de uma cópia que o git fsck não dá por íntegra, ou que ele não confere no prazo."""
    conferir_historico(raiz)
    cod = git_lido(raiz, "fsck", "--full", "--no-dangling", prazo=PRAZO_DA_CONFERENCIA)[0]
    if cod:
        raise Recusa(f"a cópia não passou na conferência do git (git fsck --full --no-dangling, código {cod}; 128: sem resposta em "
                     f"{PRAZO_DA_CONFERENCIA} s ou erro do git). Rode o comando na cópia: se ele sair com 0, publique de novo; se acusar "
                     "erro, crie outra cópia com forge-copia clone, refaça a revisão nela e publique de lá")


def sem_status(raiz, repo, pr, sha, texto):
    """E900.556: o comentário que uma publicação interrompida deixou no PR: da conta aceita, com o `texto`, a URL deste PR e nenhum
    status do `sha` apontado para ele (dois status no mesmo comentário não valem: `repetido`). Sem nenhum, ou com a lista ou os
    statuses ilegíveis: None, e o `publicar` cria outro; esta busca nunca segura um reprovado."""
    try:
        paginas = gh(raiz, ["api", "--hostname", repo[0], "--paginate", "--slurp",
                            f"repos/{repo[1]}/{repo[2]}/issues/{pr['number']}/comments?per_page=100"])
        iguais = [c for p in paginas for c in p
                  if login(c.get("user")) in contas_aceitas(raiz)
                  and normalizar(str(c.get("body"))) == normalizar(texto)
                  and c.get("html_url") == f"{pr['url']}#issuecomment-{int(c['id'])}"]
        alvos = [URL_DO_COMENTARIO.fullmatch(str(s.get("target_url"))) for s in statuses_de(raiz, repo, sha)] if iguais else []
        usados = {int(u[5]) for u in alvos if u}
        return next((c for c in iguais if int(c["id"]) not in usados), None)
    except (Recusa, KeyError, TypeError, AttributeError, ValueError):
        return None


def publicar(raiz, tipo, veredito, texto, sha, branch, bloqueantes, recomendados, exigidos, aceito=None):
    """Comentário no PR (o que ficou `sem_status`, ou um novo), releitura do corpo (`reler`), o agregado em `pending`, o status do
    contexto do papel e o agregado recalculado: falha em qualquer passo nunca deixa um `success` velho no agregado. Recusa depois
    do PR diz o que já ficou gravado.
    `aceito` vai ao `pr_aberto`; o status e o agregado ficam em `sha`, o código revisado. Devolve (url do comentário, agregado)."""
    if tipo not in CONTEXTOS or veredito not in ESTADOS or not re.fullmatch(r"[0-9a-f]{40}", sha or ""):
        raise Recusa(f"tipo `{tipo}`, veredito `{veredito}` ou commit fora da lista")
    desc = descricao(veredito, texto, bloqueantes, recomendados)  # antes de gravar qualquer coisa
    pr, gravado, controle = pr_aberto(raiz, branch, sha, aceito=aceito), "nada", pasta_de_controle(raiz)
    repo = pr["repositorio"]  # a tupla conferida do `origin`, nunca o `{owner}/{repo}` do `gh` (M18.1 A2)
    if login(gh(raiz, ["api", "user"])) not in contas_aceitas(raiz):
        raise Recusa("a conta da sessão (`gh api user`) não é a dona do `origin`; nada gravado (M1.4)")
    try:
        if ESTADOS[veredito] == "success":  # reprovar nunca espera a leitura nem é recusado pelo veredito anterior (E1.4197)
            recusar_troca(raiz, repo, sha, tipo, veredito, branch)
            conferir_copia(raiz)
        criado = sem_status(raiz, repo, pr, sha, texto)
        if criado is None:
            criado = gh(raiz, ["api", "--hostname", repo[0], "-X", "POST",
                               f"repos/{repo[1]}/{repo[2]}/issues/{pr['number']}/comments", "--input", "-"], {"body": texto})
        gravado = f"o comentário no PR #{pr['number']}"
        lido = reler(raiz, ["api", "--hostname", repo[0], f"repos/{repo[1]}/{repo[2]}/issues/comments/{int(criado['id'])}"])
        if normalizar(str(lido.get("body"))) != normalizar(texto):
            raise Recusa("o corpo devolvido pela API difere do arquivo local; status não gravado (M5.3)")
        if (url := lido.get("html_url")) != f"{pr['url']}#issuecomment-{int(criado['id'])}":
            raise Recusa(f"o comentário não é do PR #{pr['number']}: {url}")
        registrar(controle, sha, CONTEXTOS[tipo], DESCRICAO.fullmatch(desc)[2], int(criado["id"]))
        gravar_status(raiz, repo, sha, AGREGADO, "pending", f"recalculando depois de {CONTEXTOS[tipo]}")  # QA A1 do #878
        gravado += f", {AGREGADO} pending"
        gravar_status(raiz, repo, sha, CONTEXTOS[tipo], ESTADOS[veredito], desc, url)
        gravado += f", {CONTEXTOS[tipo]} {ESTADOS[veredito]}"
        estado = agregado(raiz, sha, exigidos)
        gravar_status(raiz, repo, sha, AGREGADO, *estado)
    except (Recusa, KeyError, TypeError, AttributeError, ValueError) as e:
        raise Recusa(f"{e}; já gravado: {gravado}") from None
    return url, estado
