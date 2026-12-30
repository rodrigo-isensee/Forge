#!/usr/bin/env python3
"""Forge: prepara e confere a promoção develop -> homolog (D5b, PA-5; R-FLUXO, R-CONTRIB). Só biblioteca padrão.

Uso: scripts/promover-homolog.py [--dry-run] [--ref origin/develop] [--base origin/homolog]

Passos, em ordem; para no primeiro erro:
  1. refs: só develop -> homolog (qualquer outro par, a main inclusive, é recusado); há commit a promover.
  2. pareceres: cada parecer de docs/{reviews,qa,security,devops}/ que a promoção traz (lido da ref) é `parecer: aprovado`.
     O cabeçalho com erro pelo critério do forge-check para a promoção.
  3. versão e CHANGELOG (lidos da ref): versão nova é maior que a da homolog; `## [<versão>]` existe; `[Não publicado]`
     vazio; sem fragmento em changelog.d/. Sem versão nova a promoção não é release e o CHANGELOG não é conferido
     (a mesma regra do CI, scripts/conferir-release.py --so-se-versao-mudou). Na release, `bin/forge-check pr
     release-<versão> --ref <ref> --base main`: parecer de review ou QA da release desatualizado
     ou faltando contra a main para; devops e segurança, que o forge-check pede pela leva inteira, não contam (P-N3).
     Na release, antes do forge-check pr, a retro dos erros da versão (`~/.forge-contrib/docs/retrospectivas/erros-<versão>.md`)
     existe e cobre todo erro da janela (regra 1 de docs/arquitetura/erros-pela-ferramenta.md, bin/forge_erros.py).
  4. PR develop -> homolog: abre se não houver (reusa o aberto; base que não seja a homolog para).
  5. checks: uma leitura de `gh pr checks --json`; só contam os do evento pull_request (os do push da develop, no
     mesmo sha, não são a bateria do PR); só pass/skipping passam.
  6. rótulo: a Catraca vermelha pede o rótulo `afrouxa-regra` do dono; o script só avisa, nunca o aplica.
  7. só com todo check obrigatório verde (os de CHECKS_EXIGIDOS do bin/forge-fechar, em pass) imprime o merge direto do
     tech-lead, preso ao head e sem merge automático (proibido em qualquer PR, decisão do dono); pendente ou ausente não
     imprime merge nenhum. O script NÃO mescla: o rótulo segue com o dono.
--conferir-ref <sha40> (PROMOVER-CONFERIR, Z6 e SP4): só leitura, sem fetch e sem gh; roda os passos 2 e 3 do commit
contra a origin/homolog local, ou contra o commit de `--homolog <sha40>` (o que o hook leu do remoto; a ref de commit pode
ser qualquer uma, não só a develop); rc 0 promovível, 1 não (sempre 0 ou 1).
As refs se leem pelo nome inteiro (`refs/remotes/origin/...`, `show-ref --verify`) e os objetos sem substituição; na
release, a conferência recusa o clone com `git replace`, pai enxertado, história rasa ou commit-graph que não confere,
porque o forge-check não os ignora. Só essas quatro formas: objeto adulterado à mão no clone não é detectado.
--dry-run: roda só as leituras locais dos passos 1 a 3, o forge-check pr inclusive (nenhum fetch, nenhum gh, nenhum PR, nenhuma escrita) e descreve 4 a 7.
Todo git roda pelo `git()` do bin/forge-check ao lado, como as outras ferramentas; param a cópia parcial (clone com --filter)
e a que define `remotes.origin` (grupo de remotos), `remote.origin.vcs` ou `fetch.bundleURI`, que mudam o que a busca lê.
Sem --dry-run, antes do passo 1 busca a develop, a homolog e a main do `origin` (atualiza as refs remotas; é a única escrita local),
e só se o endereço dele, como o git o resolve, é o `repository` do .claude-plugin/plugin.json ao lado (https ou ssh).
Código de saída: 0 pronta para o merge direto (checks obrigatórios verdes; ou dry-run sem problema); 1 parou (inclui
check vermelho); 3 preparada, mas o rótulo do dono por vir (rode de novo); 4 checks pendentes ou ainda sem check,
nada a mesclar (rode de novo).
Nunca: mescla, aplica rótulo, usa --force ou --no-verify, toca a main. Roda só no repositório do Forge.
Para teste, com FORGE_PROMOVER_TESTE=1: FORGE_GH substitui o `gh` e FORGE_PROMOVER_PAUSA (segundos) a espera entre leituras
repetidas; sem a variável, FORGE_GH é ignorada, com aviso.
"""
import argparse
import ast
import functools
import importlib.machinery
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

PASTAS_DE_PARECER = ("docs/reviews", "docs/qa", "docs/security", "docs/devops")
# Pastas onde um .md que não começa com `---` é documento livre, não parecer (a regra de PASTAS_LIVRES do forge-check).
PASTAS_LIVRES = ("docs/security", "docs/devops")
CATRACA = "catraca"
ROTULO = "afrouxa-regra"
CHAVE = re.compile(r"^([a-z_][a-z0-9_]*): ?(.*)$")  # a linha do frontmatter no critério do forge-check (ler_frontmatter)
PENDENTES = {"pending", "queued", "in_progress"}
FORGE_CHECK = Path(__file__).resolve().parent.parent / "bin" / "forge-check"
FORGE_ERROS = Path(__file__).resolve().parent.parent / "bin" / "forge_erros.py"  # regra 1 dos erros (P1, E14.856)
FORGE_FECHAR = Path(__file__).resolve().parent.parent / "bin" / "forge-fechar"  # fonte única dos checks obrigatórios
LIMITE_DO_GIT_S = 120  # os 5 s do `git()` do forge-check são os de um hook
PENDENTE = 4  # checks pendentes ou ainda sem check: nada a mesclar
PARECERES_DA_LEVA = ("docs/devops", "docs/security")  # com --base main, os gatilhos leem a leva inteira (P-N3)
OK = {"pass", "skipping"}
SEM_SUBSTITUICAO = {"GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": os.devnull}  # os objetos como o remoto os tem
SHA40 = re.compile(r"[0-9a-f]{40}")
MANIFESTO = Path(__file__).resolve().parent.parent / ".claude-plugin" / "plugin.json"  # o `repository` é o único que a busca lê
DESVIAM_A_BUSCA = ("remotes.origin", "remote.origin.vcs", "fetch.bundleuri")  # grupo de remotos, outro transporte, outro endereço
BRANCHES_LIDAS = ("develop", "homolog", "main")  # a main é a base do forge-check pr na release
CREDENCIAL = r"[A-Za-z0-9._~!$&'()*+,;=:%-]+"  # RFC 3986: no https, o usuário e a senha antes do `@`
USUARIO_SSH = r"[A-Za-z0-9_][A-Za-z0-9._-]*"  # sem `%`, que o git decodifica, nem delimitador de servidor


def parar(msg, codigo=1):
    print(f"promover-homolog: {msg}", file=sys.stderr)
    sys.exit(codigo)


@functools.cache
def forge_check():
    """O bin/forge-check vizinho como módulo próprio daqui (o limite de tempo trocado não alcança outro), para usar o `git()` dele."""
    carregador = importlib.machinery.SourceFileLoader("forge_check_promover", str(FORGE_CHECK))
    modulo = importlib.util.module_from_spec(importlib.util.spec_from_loader(carregador.name, carregador))
    carregador.exec_module(modulo)
    modulo.GIT_TIMEOUT_S = LIMITE_DO_GIT_S
    return modulo


def git(*args, ok_vazio=False, cru=False, em_bytes=False, ambiente=()):
    """O `git()` do forge-check na pasta atual (E900.955), com os objetos sem substituição; ele não devolve o stderr do git.
    `em_bytes`: a saída como veio, para o `nomes_z` do forge-check.
    `cru`: a saída sem a troca de CR e CRLF por LF do modo texto (o arquivo como o git o guarda; E1.2436). `ambiente`: variáveis a
    mais, só nesta chamada."""
    comando = f"git {' '.join(args)}"
    try:
        codigo, saida = forge_check().git(".", *args, bruto=True, ambiente=SEM_SUBSTITUICAO | dict(ambiente))
    except subprocess.TimeoutExpired:
        parar(f"{comando} passou de {LIMITE_DO_GIT_S} s")
    except OSError as erro:  # sem o git ou sem o forge-check ao lado: nunca o git direto
        parar(f"{comando} não rodou: {erro}")
    if codigo and not ok_vazio:
        parar(f"{comando} saiu com {codigo}; " + ("confira a rede, a credencial e a configuração desta cópia" if args[0] == "fetch"
                                                 else "rode esse comando nesta cópia para ver o erro do git"))
    if em_bytes:
        return subprocess.CompletedProcess(args, codigo, saida, b"")
    texto = saida.decode("utf-8", "replace" if cru else "strict")
    if not cru:
        texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    return subprocess.CompletedProcess(args, codigo, texto, "")


def recusar_config_da_copia():
    """Antes de qualquer passo, a config que muda o que a promoção lê para aqui, venha do arquivo que vier ou do ambiente, que a busca
    também lê. Na cópia parcial, o `git()` não busca o objeto que falta, e a leitura dele pareceria arquivo ausente. As chaves de
    `DESVIAM_A_BUSCA` fazem a busca ler outra coisa no lugar do endereço do `origin` ou além dele."""
    do_ambiente = {k: v for k, v in os.environ.items() if forge_check().GIT_CONFIG_DO_AMBIENTE.fullmatch(k)}
    nomes = git("config", "--list", "--name-only", "-z", cru=True, ambiente=do_ambiente).stdout.split("\0")
    for chave in DESVIAM_A_BUSCA:
        if chave in nomes:
            parar(f"a config desta cópia define {chave}, e a busca não leria só o endereço do origin; ache a chave com "
                  f"git config --show-origin --get-all {chave}, tire-a e rode de novo")
    if any(n.endswith((".promisor", ".partialclonefilter", "extensions.partialclone")) for n in nomes):
        parar("esta cópia é parcial (a config tem partialClone, partialclonefilter ou promisor): pode faltar objeto, e a "
              "promoção não o busca durante a leitura; rode numa cópia completa (git clone sem --filter)")


def buscar():
    """Atualiza a develop, a homolog e a main do `origin`, só do repositório do manifesto ao lado deste script. O endereço é o que a
    busca usa, já com o `url.*.insteadOf` e a config do ambiente; a forma aceita é uma lista fechada, sem nada que o git leia de outro
    jeito. As branches vão por extenso e o `--refmap=` vazio ignora o mapa da config (`remote.origin.fetch`). A recusa não mostra o
    endereço, que pode trazer credencial."""
    repositorio = json.loads(MANIFESTO.read_text(encoding="utf-8"))["repository"]
    servidor, _, caminho = repositorio.removeprefix("https://").partition("/")
    forma = (rf"(https://({CREDENCIAL}@)?{re.escape(servidor)}/|ssh://({USUARIO_SSH}@)?{re.escape(servidor)}/|"
             rf"({USUARIO_SSH}@)?{re.escape(servidor)}:){re.escape(caminho)}(\.git)?/?")
    endereco = git("ls-remote", "--get-url", "origin", cru=True).stdout.removesuffix("\n")
    if not re.fullmatch(forma, endereco, re.ASCII | re.IGNORECASE):
        parar(f"o origin desta cópia não leva a {repositorio}, e a busca leria outro repositório; rode git remote set-url origin "
              f"{repositorio} e, se a recusa seguir, tire a chave que git config --show-origin --get-regexp '^url[.]' mostrar")
    git("fetch", "--no-tags", "--refmap=", "origin", *(f"+refs/heads/{b}:refs/remotes/origin/{b}" for b in BRANCHES_LIDAS))


def sha_da_ref(nome):
    """O commit da ref de nome inteiro (`origin/x` é a remota, `x` a local), ou vazio sem ela: tag ou branch de mesmo nome curto
    não toma o lugar dela."""
    inteiro = f"refs/remotes/{nome}" if nome.startswith("origin/") else f"refs/heads/{nome}"
    return git("show-ref", "--verify", "--hash", inteiro, ok_vazio=True).stdout.strip()


def mostrar(ref, caminho, cru=False):
    """Texto do arquivo na ref; None se não existe lá."""
    r = git("show", f"{ref}:{caminho}", ok_vazio=True, cru=cru)
    return r.stdout if r.returncode == 0 else None


def nomes_md(comando, *args):
    """Os `.md` (`.MD` também) de uma lista de arquivos do git, com o nome como está no disco: sem o `-z`, o git põe entre aspas o nome
    com acento, aspas ou controle, e o arquivo sairia da conta. O byte fora do UTF-8 fica no nome, que segue abrindo o arquivo."""
    return [n for n in forge_check().nomes_z(git(comando, "-z", *args, em_bytes=True).stdout) if n.lower().endswith(".md")]


def imprimivel(texto):
    """O texto numa linha só: com quebra de linha, controle ou byte fora do UTF-8 (que o `print` não grava), sai com escape."""
    return texto if texto.isprintable() else repr(texto)


def frontmatter(texto):
    linhas = texto.splitlines()
    if not linhas or linhas[0].strip() != "---":
        return None
    campos = {}
    for linha in linhas[1:]:
        if linha.strip() == "---":
            return campos
        if ":" in linha:
            chave, _, valor = linha.partition(":")
            campos[chave.strip()] = valor.strip()
    return None


def frontmatter_limpo(texto):
    """Sem erro pelo critério do forge-check (ler_frontmatter): a primeira linha é `---` e cada linha, cortada só no LF, é
    `chave: valor` em coluna 0 e minúscula, sem chave repetida nem lista malformada; outro separador de linha (CR solto, FF,
    U+2028...) é erro (E1.2436)."""
    if texto.split("\n")[0].strip() != "---":
        return False
    vistas = set()
    for linha in texto.split("\n")[1:]:
        if len(linha.splitlines()) > 1:
            return False
        if linha.strip() == "---":
            return True
        if not linha.strip():
            continue
        m = CHAVE.match(linha)
        if not m or m.group(1) in vistas or m.group(2).strip().startswith("[") != m.group(2).strip().endswith("]"):
            return False
        vistas.add(m.group(1))
    return False


def versao_de(ref, vazio="0.0.0"):
    texto = mostrar(ref, ".claude-plugin/plugin.json")
    try:
        return json.loads(texto)["version"] if texto else vazio
    except (ValueError, KeyError, TypeError):
        return vazio


def tupla(versao):
    try:
        return tuple(int(p) for p in versao.split("."))
    except ValueError:
        parar(f"versão que não é X.Y.Z: {versao}")


def conferir_refs(ref, base):
    if "main" in (ref.split("/")[-1], base.split("/")[-1]):
        parar("a main é só do dono (R-MAIN); este script só promove develop -> homolog (R-FLUXO)")
    if ref not in ("origin/develop", "develop") or base not in ("origin/homolog", "homolog"):
        parar(f"par fora do fluxo ({ref} -> {base}); só origin/develop -> origin/homolog (R-FLUXO)")
    shas = [sha_da_ref(r) for r in (ref, base)]
    for r, sha in zip((ref, base), shas):
        if not sha:
            parar(f"não achei a ref {r}; rode git fetch origin (ou tire o --dry-run)")
    n = int(git("rev-list", "--count", f"{shas[1]}..{shas[0]}").stdout.strip() or 0)
    if n == 0:
        parar(f"nada a promover: {ref} não tem commit que {base} não tenha")
    print(f"refs: {ref} está {n} commit(s) à frente de {base}")
    return shas


def conferir_pareceres(ref, base):
    nomes = nomes_md("diff", "--name-only", "--no-renames", "--diff-filter=AMT", base, ref, "--", *PASTAS_DE_PARECER)
    arquivos = [n for n in nomes if not Path(n).name.startswith("_") and str(Path(n).parent) in PASTAS_DE_PARECER]
    problemas, outros = [], []
    for arquivo in sorted(arquivos):
        texto = mostrar(ref, arquivo, cru=True)  # o CR solto chega ao frontmatter_limpo (E1.2436)
        campos = frontmatter(texto or "")
        if texto is None:  # está na lista, mas não se lê: nunca documento livre
            problemas.append(f"{arquivo}: não consegui ler o arquivo na ref")
        elif not git("ls-tree", ref, "--", arquivo, cru=True).stdout.startswith("100"):  # o texto do link é só o destino dele
            problemas.append(f"{arquivo}: é link ou submódulo; ponha o próprio arquivo no lugar")
        elif str(Path(arquivo).parent) in PASTAS_LIVRES and not texto.startswith("---"):  # documento livre (forge-check)
            outros.append(arquivo)
        elif campos is not None and campos.get("contrato") == "0" and "parecer" not in campos and frontmatter_limpo(texto):  # anterior ao contrato (E1.1685; E1.2385)
            outros.append(arquivo)
        elif campos is None:
            problemas.append(f"{arquivo}: sem frontmatter")
        elif campos.get("parecer") != "aprovado":
            problemas.append(f"{arquivo}: parecer '{campos.get('parecer', '')}' (esperado aprovado)")
        elif not frontmatter_limpo(texto):  # o aprovado só conta com o cabeçalho que o forge-check lê sem erro (E900.913)
            problemas.append(f"{arquivo}: cabeçalho malformado (uma `chave: valor` por linha, sem repetir)")
    if problemas:
        parar("pareceres não aprovados na ref:\n  " + "\n  ".join(map(imprimivel, problemas)))
    print(f"pareceres: {len(arquivos) - len(outros)} arquivo(s) da promoção, todos aprovados")
    if outros:
        print(f"pareceres: {len(outros)} documento(s) livre(s), fora da conta: {', '.join(map(imprimivel, outros))}")


def conferir_versao(ref, base):
    atual, anterior = versao_de(ref), versao_de(base)
    print(f"versão: homolog {anterior} | develop {atual}")
    if atual == anterior:
        print("versão: sem versão nova, a promoção não é release; CHANGELOG não conferido (como o CI)")
        return atual
    if tupla(atual) < tupla(anterior):
        parar(f"a versão da develop ({atual}) é menor que a da homolog ({anterior})")
    # FECHAR-1C-LISTA-UNICA (PR B): os três problemas de CHANGELOG saem juntos num parar só; a versão menor para antes.
    problemas = []
    changelog = mostrar(ref, "CHANGELOG.md") or ""
    if not re.search(rf"^## \[{re.escape(atual)}\]", changelog, re.M):
        problemas.append(f"CHANGELOG.md sem a entrada '## [{atual}]' na {ref}")
    m = re.search(r"^## \[Não publicado\][^\n]*\n(.*?)(?=^## |\Z)", changelog, re.M | re.S)
    if m and any(linha.strip() for linha in m.group(1).splitlines()):
        problemas.append(f"'## [Não publicado]' com conteúdo na {ref}; converta em '## [{atual}] - data'")
    pendentes = [n for n in nomes_md("ls-tree", "--name-only", ref, "changelog.d/") if Path(n).name.lower() != "readme.md"]
    if pendentes:
        # o forge-changelog só junta o `.md` minúsculo; a versão já está no manifesto, e o `release` sem `--anexar` a recusaria
        troca = "" if all(n.endswith(".md") for n in pendentes) else "troque a extensão em maiúsculas para .md (git mv) e depois "
        problemas.append(f"fragmento(s) pendente(s) na {ref}: {', '.join(map(imprimivel, pendentes))}; {troca}"
                         f"rode bin/forge-changelog release --anexar {atual}")
    if problemas:
        parar(f"CHANGELOG: {len(problemas)} problema(s):\n  " + "\n  ".join(problemas))
    print(f"CHANGELOG: entrada [{atual}] presente, [Não publicado] vazio, changelog.d/ sem fragmentos")
    return atual


def conferir_contra_main(ref, versao):
    """P-N3: o parecer da release vale contra a main antes de a versão entrar na homolog (forge-check pr, lido da ref)."""
    pedido = f"release-{versao}"
    comando = [sys.executable, "-I", str(FORGE_CHECK), "pr", pedido, "--ref", ref, "--base", "main"]
    print(" ".join(["forge-check", *comando[3:]]))
    try:
        r = subprocess.run(comando, capture_output=True, text=True, timeout=300)
    except (subprocess.TimeoutExpired, OSError) as e:
        parar(f"forge-check pr {pedido} contra a main não rodou: {e}")
    linhas = r.stdout.splitlines()
    da_leva = [linha for linha in linhas if linha.startswith(PARECERES_DA_LEVA)]
    if r.returncode and (len(da_leva) < len(linhas) or not linhas):
        citado = (r.stdout + r.stderr).strip().replace("\n", "\n  ")
        parar(f"forge-check pr {pedido} contra a main: parecer desatualizado ou faltando; peça novo parecer antes de promover "
              f"(a branch da release é melhoria/{pedido}, R-FLUXO):\n  {citado}")
    for linha in da_leva:
        print(f"forge-check pr: não conta (devops e segurança são dos PRs da leva, não da release): {linha}")
    print(f"forge-check pr: pareceres de review e QA de {pedido} valem contra a main")


def sem_aspas(caminho):
    """O caminho como está no disco: o git o escreve entre aspas, com escape de C, quando tem acento, aspas ou controle."""
    return os.fsdecode(ast.literal_eval(f"b{caminho}")) if caminho.startswith('"') else caminho


def conferir_sem_substituicao():
    """O forge-check roda o git sem as variáveis GIT_* e leria o estado local do clone no lugar do que o remoto tem. Recusa
    só quatro formas: ref de `git replace`, pai enxertado, clone raso e commit-graph que não confere com os objetos (o desta
    cópia e o de cada alternate). Não confere o conteúdo dos objetos: um adulterado à mão no clone passa."""
    recusa = "; a release não se confere com ele"
    if git("for-each-ref", "--count=1", "refs/replace/").stdout.strip():
        parar("há substituição de objeto (git replace) neste clone, que o forge-check não ignora" + recusa +
              " (veja git replace -l)")
    comum = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir").stdout.strip())
    for nome, remedio in (("info/grafts", "apague o arquivo"), ("shallow", "rode git fetch --unshallow")):
        if (comum / nome).exists():
            parar(f"há {comum / nome} neste clone, que muda a história que o forge-check lê{recusa} ({remedio})")
    contagem = git("-c", "core.quotePath=true", "count-objects", "-v").stdout.splitlines()
    alternados = [sem_aspas(linha.partition(": ")[2]) for linha in contagem if linha.startswith("alternate: ")]
    for pasta in (str(comum / "objects"), *alternados):
        if git("commit-graph", "verify", "--no-progress", f"--object-dir={pasta}", ok_vazio=True).returncode:
            parar(f"o commit-graph de {pasta} não confere com os objetos{recusa} "
                  "(rode git commit-graph write --reachable nesse repositório)")


def conferir_retro_de_erros(versao):
    """Regra 1 dos erros (E14.1058): a release só passa com a retro dos erros da versão completa na pasta de controle
    (~/.forge-contrib). Falha fechada: sem o módulo, sem a retro ou com erro da janela fora dela, para."""
    raiz = Path.home() / ".forge-contrib"
    try:
        spec = importlib.util.spec_from_file_location("forge_erros", FORGE_ERROS)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        faltas = modulo.falta_na_retro(raiz, versao)
    except Exception as erro:  # noqa: BLE001 - qualquer falha da leitura é "não promovível"
        parar(f"retro dos erros da {versao} não conferida ({erro!r}); a promoção não passa")
    if faltas:
        parar(f"retro dos erros da {versao} incompleta em {raiz}, {len(faltas)} motivo(s), os 20 primeiros abaixo "
              "(o agile-coach a grava antes da promoção):\n  " + "\n  ".join(faltas[:20]))
    print(f"retro dos erros: {versao} com todo erro da janela classificado")


def exigir_commit(opcao, sha):
    if not SHA40.fullmatch(sha) or git("rev-parse", "--verify", "-q", f"{sha}^{{commit}}", ok_vazio=True).returncode:
        parar(f"{opcao} quer o sha de 40 hex de um commit que exista: {sha!r}")


def conferir_ref(sha, homolog=None):
    """PH-1 (PROMOVER-CONFERIR): os passos 2 e 3 do sha contra a homolog (`homolog`, ou a origin/homolog local), sem fetch,
    sem gh e sem conferir_refs."""
    exigir_commit("--conferir-ref", sha)
    if homolog is not None:
        exigir_commit("--homolog", homolog)
    base = homolog  # um sha só para todas as leituras
    if base is None:
        base = sha_da_ref("origin/homolog")
    if not base:
        parar("não achei a ref origin/homolog; rode git fetch origin")
    # FECHAR-1C-LISTA-UNICA: cada conferência é um passo isolado; o parar dela (já dito no stderr) conta 1 falha e o passo
    # seguinte roda (toda saída de um passo conta: nenhum sai com 0). A release é decidida pela versão do sha, não pelo
    # retorno de conferir_versao: CHANGELOG quebrado não esconde a retro nem o forge-check pr contra a main.
    versao = versao_de(sha)
    passos = [(conferir_pareceres, sha, base), (conferir_versao, sha, base)]
    if versao_de(base) != versao:
        passos.append((conferir_sem_substituicao,))
        passos += [(conferir_retro_de_erros, versao), (conferir_contra_main, sha, versao)]  # PH-1: o portão do passo 3
    falhas = 0
    for conferencia, *argumentos in passos:
        try:
            conferencia(*argumentos)
        except SystemExit:
            falhas += 1
    if falhas:
        print(f"promover-homolog: conferir-ref: {falhas} problema(s); não promovível", file=sys.stderr)
        return 1
    print(f"conferir-ref: {sha} promovível para a homolog")
    return 0


def comando_gh():
    if os.environ.get("FORGE_PROMOVER_TESTE") == "1":
        return os.environ.get("FORGE_GH", "gh")
    if os.environ.get("FORGE_GH"):
        print("aviso: FORGE_GH só vale com FORGE_PROMOVER_TESTE=1; usando o gh real.", file=sys.stderr)
    return "gh"


def ler(gh, *args, tentativas=3):
    """Leitura idempotente do gh; repete o erro passageiro (502) até 3 vezes e devolve (código, saída)."""
    pausa = float(os.environ.get("FORGE_PROMOVER_PAUSA", "3")) if os.environ.get("FORGE_PROMOVER_TESTE") == "1" else 3.0
    for i in range(tentativas):
        try:
            r = subprocess.run([gh, *args], capture_output=True, text=True, timeout=120)
            cod, saida = r.returncode, r.stdout + (r.stderr if r.returncode else "")
        except (subprocess.TimeoutExpired, OSError) as e:
            cod, saida = 1, str(e)
        if cod == 0 or i == tentativas - 1:
            return cod, saida
        time.sleep(pausa)


def pr_aberto(gh):
    cod, saida = ler(gh, "pr", "list", "--head", "develop", "--state", "open", "--json", "number,baseRefName",
                     "--jq", '.[] | "\\(.number) \\(.baseRefName)"')
    if cod:
        parar(f"não consegui ler os PRs abertos da develop: {saida.strip()}")
    linhas = [l.split() for l in saida.splitlines() if l.strip()]
    for numero, base in linhas:
        if base != "homolog":
            parar(f"o PR aberto #{numero} da develop tem base {base}, não homolog; a main é só do dono (R-MAIN)")
    return linhas[0][0] if linhas else None


def corpo_do_pr(versao, ref, base):
    return (f"## Projeto de origem\nForge (promoção da fábrica, {ref} para {base}, versão {versao}).\n\n"
            f"## Situação observada\nA develop tem commits que a homolog não tem; pareceres, versão e CHANGELOG conferidos por "
            f"scripts/promover-homolog.py.\n\n## O que muda\nO conjunto de {base}..{ref}; ver o diff.\n\n"
            "## Como medir\nBateria completa do PR e checks verdes; o merge é do tech-lead (merge commit, R-FLUXO).\n\n"
            f"## Checklist\n- [ ] Rótulo `{ROTULO}` pedido ao dono (marque só se a leva afrouxa regra protegida; o dono aplica o rótulo)\n")


def ler_checks(gh, numero):
    """Só os checks do evento pull_request do PR: os do push da develop (mesmo sha) não são a bateria do PR."""
    _cod, saida = ler(gh, "pr", "checks", numero, "--json", "name,bucket,event,link", tentativas=1)
    try:
        todos = json.loads(saida)
    except ValueError:
        todos = None
    if not isinstance(todos, list):
        return None, [], saida
    estados, linhas = [], []
    for c in todos:
        if not isinstance(c, dict) or c.get("event") != "pull_request":
            continue
        m = re.search(r"/runs/(\d+)/job/(\d+)", str(c.get("link", "")))
        run, job = m.groups() if m else ("?", "?")
        estados.append((c.get("name"), c.get("bucket")))
        linhas.append(f"check {c.get('name')} {c.get('bucket')} run={run} job={job}")
    return estados, linhas, saida


def conferir_ref_e_versao(args):
    """Passos 1 a 3: refs, pareceres, versão e CHANGELOG (e o forge-check pr contra a main). Devolve a versão e o sha."""
    ref, base = args.ref, args.base
    if args.dry_run:
        print("promover-homolog --dry-run: nada será escrito (sem fetch, sem gh, sem PR); passos 1 a 3 leem as refs locais.")
    else:
        buscar()
    ref, base = conferir_refs(ref, base)  # daqui em diante, o sha de cada ref: o mesmo em todas as leituras
    print("[1] refs conferidas")
    conferir_pareceres(ref, base)
    print("[2] pareceres na ref")
    versao = conferir_versao(ref, base)
    if versao != versao_de(base):
        conferir_sem_substituicao()
        conferir_retro_de_erros(versao)  # passo 3: a retro dos erros antes da release
        conferir_contra_main(ref, versao)
    else:
        print("forge-check pr: sem versão nova, sem pedido de release; não roda contra a main")
    print("[3] versão, CHANGELOG e forge-check pr contra a main")
    return versao, ref


def simular_passos_do_pr(comando_merge):
    """--dry-run: descreve os passos 4 a 7 sem chamar o gh."""
    gh = comando_gh()
    print(f"[4] {gh} pr create --base homolog --head develop (só se não houver PR aberto; PR com base que não seja homolog para)")
    print(f"[5] checks: {gh} pr checks <PR> --json (uma leitura; só os do evento pull_request; só pass/skipping passam; pendente sai com {PENDENTE}, sem merge)")
    print(f"[6] rótulo: catraca vermelha pede o rótulo {ROTULO} do dono; o script nunca o aplica")
    print(f"[7] só com os checks obrigatórios em pass, imprime o merge direto do tech-lead, sem merge automático ({comando_merge}); o script não mescla")
    print("dry-run concluído: nada foi alterado.")
    return 0


def abrir_ou_reusar_pr(gh, versao, ref, base):
    """Passo 4: reusa o PR aberto da develop ou abre um para a homolog. Devolve o número."""
    numero = pr_aberto(gh)
    if numero:
        print(f"[4] PR #{numero} já aberto; reusado")
        return numero
    criado = subprocess.run([gh, "pr", "create", "--base", "homolog", "--head", "develop", "--title",
                             f"chore(promoção): develop para homolog ({versao})", "--body",
                             corpo_do_pr(versao, ref, base)], capture_output=True, text=True)
    if criado.returncode:
        parar(f"não consegui abrir o PR: {criado.stderr.strip()}")
    numero = pr_aberto(gh)
    if not numero:
        parar("abri o PR, mas não o achei na leitura seguinte; confira no GitHub")
    print(f"[4] PR #{numero} aberto (develop -> homolog)")
    return numero


def esperar_checks(motivo):
    """Checks obrigatórios ainda não todos verdes: nenhum comando de merge (o automático é proibido); sai com PENDENTE."""
    print(motivo)
    print("[7] sem comando de merge: falta check obrigatório verde; rode este script de novo quando os checks terminarem")
    return PENDENTE


def checks_obrigatorios():
    """Nomes dos checks obrigatórios: CHECKS_EXIGIDOS do bin/forge-fechar (pares workflow/nome; vale o nome, como lá)."""
    try:
        texto = FORGE_FECHAR.read_text(encoding="utf-8")
    except OSError as e:
        parar(f"não li os checks obrigatórios em {FORGE_FECHAR}: {e}; nada a mesclar")
    m = re.search(r"^readonly CHECKS_EXIGIDOS=\((.*)\)$", texto, re.M)
    pares = re.findall(r'"([^"]+)"', m.group(1)) if m else []
    if not pares:
        parar(f"CHECKS_EXIGIDOS não achada ou vazia em {FORGE_FECHAR}; sem check obrigatório não há merge")
    return [par.split("/", 1)[-1] for par in pares]


def conferir_obrigatorios(estados):
    """Cada check obrigatório tem execução do PR e só em pass. Devolve os que faltam; skipping num obrigatório para."""
    faltam = []
    for nome in checks_obrigatorios():
        buckets = {e for n, e in estados if n == nome}
        if not buckets:
            faltam.append(nome)
        elif buckets != {"pass"}:
            parar(f"check obrigatório {nome} fora de pass ({', '.join(sorted(buckets))}); nada a mesclar")
    return faltam


def avisar_rotulo(gh, numero):
    """Passo 6 com a catraca vermelha: diz se o rótulo do dono falta ou se a leitura é velha. Devolve 3."""
    cod, rotulos = ler(gh, "pr", "view", numero, "--json", "labels", "--jq", ".labels[].name")
    if cod:
        parar(f"não consegui ler os rótulos do PR: {rotulos.strip()}")
    if ROTULO in rotulos.split():
        print(f"[6] rótulo {ROTULO} aplicado, mas a catraca ainda está vermelha (leitura velha?); rode de novo")
    else:
        print(f"[6] a catraca está vermelha: a leva toca caminho de controle; o dono aplica o rótulo {ROTULO} (o script nunca o aplica)")
    return 3


def decidir_pelos_checks(gh, numero, sha, comando_merge):
    """Passos 5 a 7: lê os checks do PR e decide entre parar, pedir o rótulo, esperar ou liberar o merge."""
    estados, linhas, saida = ler_checks(gh, numero)
    print("[5] checks")
    print("\n".join(linhas))
    if estados is None and saida.strip() and "no checks reported" not in saida.lower():
        parar(f"não consegui ler os checks: {saida.strip()}")
    if not estados:
        return esperar_checks("nenhum check do evento pull_request apareceu ainda.")
    vermelhos = [(n, e) for n, e in estados if e not in OK and e not in PENDENTES and not (n == CATRACA and e == "fail")]
    if vermelhos:
        parar("check vermelho ou desconhecido: " + ", ".join(f"{n}={e}" for n, e in vermelhos) + "; corrija e rode de novo")
    pendente = any(e in PENDENTES for _, e in estados)
    if any(n == CATRACA and e == "fail" for n, e in estados):
        return avisar_rotulo(gh, numero)
    print(f"[6] rótulo: a catraca não pede o rótulo {ROTULO}")
    if pendente:
        return esperar_checks("checks ainda pendentes.")
    faltam = conferir_obrigatorios(estados)
    if faltam:
        return esperar_checks(f"check obrigatório ainda sem execução do PR: {', '.join(faltam)}.")
    print("checks verdes.")
    print(f"head: {sha}")
    print(f"[7] pronta para o merge do tech-lead, logo depois desta leitura (se passar tempo, rode de novo); este script não mescla. "
          f"Merge direto, preso ao head, sem merge automático: {comando_merge}")
    return 0


def promover(args):
    versao, sha = conferir_ref_e_versao(args)
    comando_merge = f"gh pr merge develop --merge --match-head-commit {sha}"
    if args.dry_run:
        return simular_passos_do_pr(comando_merge)
    gh = comando_gh()
    numero = abrir_ou_reusar_pr(gh, versao, args.ref, args.base)
    return decidir_pelos_checks(gh, numero, sha, comando_merge)


def main():
    """No --conferir-ref o rc é só 0 ou 1: erro de opção (2) e exceção viram 1 (C-3)."""
    so_ler = any(a.split("=")[0] == "--conferir-ref" for a in sys.argv[1:])
    try:
        principal()
    except SystemExit as saida:
        if so_ler and saida.code not in (0, None):
            sys.exit(1)
        raise
    except Exception as erro:  # noqa: BLE001 - no modo de leitura, toda exceção é "não promovível"
        if not so_ler:
            raise
        parar(f"--conferir-ref não concluiu: {erro!r}")


def principal():
    ap = argparse.ArgumentParser(prog="promover-homolog", description="Prepara e confere a promoção develop -> homolog.",
                                 allow_abbrev=False)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--ref", default="origin/develop")
    ap.add_argument("--base", default="origin/homolog")
    ap.add_argument("--conferir-ref", metavar="SHA40")
    ap.add_argument("--homolog", metavar="SHA40")
    args = ap.parse_args()
    if args.homolog is not None and args.conferir_ref is None:
        parar("--homolog só vale com --conferir-ref")
    topo = git("rev-parse", "--show-toplevel", ok_vazio=True)
    if topo.returncode:
        parar("rode dentro do repositório do Forge")
    os.chdir(topo.stdout.strip())
    try:
        nome = json.loads(Path(".claude-plugin/plugin.json").read_text(encoding="utf-8")).get("name")
    except (OSError, ValueError):
        nome = None
    if nome != "forge":
        parar("este não é o repositório do Forge (sem .claude-plugin/plugin.json com name forge); a promoção é do tech-lead no Forge (R-CONTRIB)")
    recusar_config_da_copia()
    sys.exit(conferir_ref(args.conferir_ref, args.homolog) if args.conferir_ref is not None else promover(args))


if __name__ == "__main__":
    main()
