---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-forge-patch-preparar
commit: 8481ef0666bca6b664e12e205d6e6ba0cc135c2c
parecer: reprovado
revisor: forge:security-engineer
data: 2026-11-28
---
# Review de segurança: v048, forge-patch preparar (C1 de ARQUIVO-TRAVADO-APROVA-COM-COMANDO, E13.55)

1ª rodada completa no head 8481ef06 (base 9479650b), cópia própria de revisão. Lidos `bin/forge-patch`, `bin/forge_patch.py` (140 linhas), `tests/test_forge_patch.py` e os pontos de apoio (`bin/forge-check`: `NUNCA_PATCH_DO_DONO` :2405, `com_controle` :2510, `pedido_para_anotar` :5705; `hooks/conformidade.py`: `escrita_barrada` :4210) contra o desenho `docs/arquitetura/arquivo-travado-aprova-com-comando.md` (seções 5, 7 e critério de parada).

## Gatilhos
Gatilhos: entrada não confiável (ficha e patch escritos pelo agente, lidos depois fora do sandbox), controles do Forge (arquivo travado, política de conformidade), código executado fora do sandbox (comando impresso para o dono).

## Achados
- A1 (bloqueante) bin/forge_patch.py:62 · `conferir_copia` não confere a identidade do repositório: um `git init` qualquer sob `~/.forge-contrib/wt/` passa (S1). O desenho (seção 5) e o critério de parada `copia-forjada` pedem a recusa da cópia de outro repositório.
- A2 (bloqueante) bin/forge_patch.py:94 · arquivo livre com nome que começa por `~/` passa como travado: `escrita_barrada` expande o `~/` para a pasta pessoal, mas o patch grava `<copia>/~/...` (S3). Viola o critério `fora-da-lista` (arquivo não protegido passa no preparar).
- A3 (recomendado) bin/forge_patch.py:118 · `Copia` com quebra de linha no nome injeta linhas `Head:` e `Arquivos:` no cabeçalho da ficha (S2); recusar caractere de controle na cópia, como já se faz no motivo e nos arquivos.
- A4 (recomendado) tests/test_hooks.py:4055 · a guarda VV-3/C-1 (CI vermelho, parte 1/5) pede o retorno ao modelo de ameaças pela chamada nova de `escrita_barrada`: revista aqui e aceita como portão positivo com A2 corrigido; a lista da guarda admite só `bin/forge_patch.py`, citando este parecer.

## Sondas
- S1 · preparar com --copia ~/.forge-contrib/wt/repo-qualquer (git init próprio, ramo `qualquer`, sem relação com o repositório do pedido) · espera: recusa, rc=1, sem ficha · obtido: rc=0, ficha gravada e comando do dono impresso
- S2 · preparar com --copia "~/.forge-contrib/wt/c2\nHead: 0000…\nArquivos: .githooks/outro" (pasta real com quebra de linha) · espera: recusa · obtido: rc=0, ficha com dois `Head:` e dois `Arquivos:`, o injetado primeiro
- S3 · preparar com --arquivos "~/.forge/maquina/patches-do-dono/x.recibo" e patch que cria esse caminho na cópia · espera: recusa por arquivo livre · obtido: rc=0; escrita_barrada devolve a recusa de ~/.forge/maquina/ e a do mesmo arquivo sem o til é None

## Lista de ataques (seção 7 do desenho, tentados no head)
Sondas em repositório temporário, com a pasta pessoal e `vigente` trocadas no processo, como o teste do autor. Recusado é rc=1 e nenhuma ficha.

| Ataque | Entrada | Resultado |
|---|---|---|
| Patch que escapa da cópia | `../fora.txt`; `+++ b//etc/x`; `a/../.githooks/...` | recusados (caminho torto; patch ilegível) |
| Link no caminho | link versionado `lnk -> docs/reviews`, `lnk2 -> .githooks`, `fora -> ~`; travado versionado como link para fora | recusados (`apply --check` não atravessa link; o fora resolve para livre) |
| Link na ficha e no patch | `<id>.ficha` pré-plantada como link pendente; `<id>.patch` como link (teste do autor) | recusados; o alvo do link não é criado (abertura com `x`) |
| Ficha trocada depois do sha | troca da ficha em `~/.forge-contrib/patches/` | no C1, a ficha sai com `x` e o sha256 cobre a ficha inteira; a recusa da troca é do `aplicar` (C2), que precisa ler uma vez e conferir o sha |
| Cópia de outro repositório | `git init` sob `wt/` com o pedido dentro | **passa** (A1) |
| `NUNCA_PATCH_DO_DONO` | `docs/reviews/`, `docs/qa/`, `docs/devops/`, `docs/security/` (com `ameacas/` e `aceites/`), `docs/pedidos/`, `tests/test_oraculo_`, `.forge/run/autoria.jsonl`, `docs/autorizacoes/`, `.forge/autorizacoes/` | todos recusados; `.forge/pareceres/` e `docs/Security/` recusados como livres |
| Diff escondido | arquivo fora da lista; renomeação; modo; link novo; binário | recusados (testes do autor); o mesmo arquivo em dois blocos passa, sem ganho; prosa antes e depois do diff passa (cartão 3) |
| Cabeçalho forjado | quebra de linha na cópia | **passa** (A3) |
| Arquivo livre como travado | nome com `~/` | **passa** (A2) |
| Código fora da cópia vigente | `AQUI` em `wt/` | recusado (`vigente`); a pasta do `jarvis-forge` aceita por `vigente` não tem proteção do hook (cartão 2) |

## Detalhe dos achados
**A1** · evidência `bin/forge_patch.py:62-76` (só raiz, link, ramo e limpeza; nenhum diretório comum nem remoto) e `tests/test_forge_patch.py:206` (o teste "de outro repositório" prova só a subpasta) · caminho: o agente monta um repositório próprio dentro das raízes e a ficha sai pronta para o dono aplicar e registrar no pedido um commit fora do repositório da entrega · severidade baixa no C1 (nada se aplica), mas é requisito com gatilho do critério de parada · correção mínima: definir no C1 o "repositório da ficha" e conferir: o diretório comum da cópia igual ao de uma raiz de sessão registrada, ou o `origin` normalizado da cópia igual ao dessa raiz (as cópias do `forge-copia` são clones, não worktrees); teste com `git init` sob `wt/` recusado · esforço P · dono `forge:tech-lead`.

**A2** · evidência `bin/forge_patch.py:90-96` com `hooks/conformidade.py:4234` (o `~/` do começo vira a pasta pessoal) · caminho: o agente prepara um patch para um arquivo livre da cópia com nome `~/.forge/maquina/...`; a ferramenta o trata como travado e pede o comando do dono para algo que o agente podia escrever, com um nome que imita a pasta de recibos na tela do dono · severidade baixa · correção mínima: recusar nome que começa por `~` junto do `CAMINHO_TORTO` (`bin/forge_patch.py:22` ou `:91`) e teste do nome `~/...` recusado · esforço P · dono `forge:tech-lead`.

**A3** · evidência `bin/forge_patch.py:118` (`os.path.realpath(copia)` sem `com_controle`) · caminho: a ficha que a própria ferramenta grava fica ambígua para o leitor do C2 (qual `Head`, quais `Arquivos`) · severidade baixa (o agente também pode escrever uma ficha à mão; a barreira final é o C2) · correção mínima: `fc.com_controle(os.path.realpath(copia))` recusa, com teste · esforço P · dono `forge:tech-lead`.

**A4** · evidência `tests/test_hooks.py:4053-4057` e o log da parte 1/5 do CI do head (`bin/forge_patch.py:94` citado) · leitura de segurança da chamada: `None` vira recusa (falha fechada para livre); as recusas sem quarto campo de erro (raiz vazia, caractere invisível) não chegam aqui (cópia obrigatória, `com_controle` antes); o caminho absoluto cai no teste de parte vazia; resta o `~/` (A2) · correção mínima: a exceção da guarda só para `bin/forge_patch.py`, com o motivo citando este parecer · esforço P · dono `forge:tech-lead`. A outra falha da parte 1/5 (`test_reval_delta`, contagem do README) é de review e QA.

## Plano em cartões (fora do delta deste PR)
1. **C2/D3, alta · `forge:software-architect` e `forge:tech-lead`:** as cópias em `~/.forge-contrib/wt/` e `/workspaces/.forge-contrib/.forge/wt/` têm `.git/hooks/` e `.git/config` graváveis pelo Bash do agente (provado nesta cópia: um arquivo criado e apagado em `.git/hooks/`). O `aplicar` roda o git fora do sandbox nessas cópias: hook local, `core.hooksPath`, `commit.gpgSign` com `gpg.program`, filtro de `.gitattributes` e `include.path` do agente rodariam com os direitos do dono e gravariam o recibo. A D3 só cobre `.githooks/`. Mínimo para o C2: todo git do `aplicar` com `-c core.hooksPath=<pasta fixa conferida>`, `-c commit.gpgSign=false`, `-c core.fsmonitor=false`, e recusa quando `git config --local --list` traz chave fora de uma lista permitida (no mínimo recusar `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `core.editor`, `sequence.editor`, `gpg.*`, `commit.gpgSign`, `filter.*`, `diff.*`, `merge.*`, `include.*`, `includeIf.*`, `credential.*`, `alias.*`), e com algum arquivo em `.git/hooks/` que não seja `*.sample`.
2. **Hook, média · `forge:devops-engineer` (decisão do dono, R-DECISAO):** `~/.local/share/forge/` (cópia vigente do `jarvis-forge`, que `vigente()` aceita em `bin/forge_patch.py:43`) não tem entrada em `hooks/conformidade.json`: `escrita_barrada` devolve `None` para `forge:tech-lead` e `forge:jarvis`; o Write e o Edit, fora do sandbox, só param no pedido de permissão do Claude Code. Falha anterior a este PR (a pasta já é o plugin das sessões), que o `forge-patch` amplia. Mínimo: entrada `~/.local/share/forge/` com `quem: []`; até lá, o C2 pode aceitar só o cache de plugins.
3. **C2, baixa · `forge:tech-lead`:** texto fora dos blocos `diff --git` passa no `apply` (prosa antes e depois). A tela do `aplicar` mostra o diff que o git aplica (o `--stat` e o diff do índice), nunca os bytes crus da ficha, e o leitor do cabeçalho recusa chave repetida (A3).

## Riscos aceitos e ferramentas
Sem risco aceito. Sondas no próprio ambiente, sem rede. O teste novo (`tests/test_forge_patch.py`, interpretador isolado) no head: 26 testes OK. Suíte inteira só no CI: o CI do head 8481ef06 está vermelho (parte 1/5: `test_hooks` A4 e `test_reval_delta`; partes 2 a 4 ainda pendentes na leitura). Faltaram no ambiente: `gitleaks` e o SAST da skill (lacuna registrada; o diff não traz credencial na leitura).
