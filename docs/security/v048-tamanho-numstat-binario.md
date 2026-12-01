---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-tamanho-numstat-binario
commit: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 TAMANHO-NUMSTAT-BINARIO (PR #1113, E14.1157), 1ª rodada

Gatilhos: controles-do-forge (`bin/forge_tamanho.py`, guarda H1 do tamanho; lida por `bin/forge-check` e `bin/forge-fechar`), entrada-nao-confiavel (`.gitattributes` e conteúdo do diff vêm do autor).

Escopo: só o diff `223f4d83..5d076f33` (`bin/forge_tamanho.py:12,23-35`, testes, mutantes, fragmento). Fecha o achado alto do E14.251: o arquivo de código com `-` no `--numstat` (binário, `-diff`) contava 0; agora vale `LINHAS_SEM_CONTAGEM` (teto + 1), falha fechada. A meia contagem (`2` e `-`) também cai no ramo do teto (`tests/test_forge_tamanho.py:41-42`).

## CI
- ci: 5d076f3340b16c8cd884a29c395e97a9ef4e2ce8 verde

Lido de `gh pr checks 1113` (run 46702332769, head 5d076f33, suíte 10/10, passos, verificações longas, instalação, teto de pulados, catraca). Rodado aqui: `tests.test_forge_tamanho` (43 testes, OK) e as sondas abaixo.

Sondas: todas por `contagens_do_intervalo` (`bin/forge-check:2623`, o mesmo `diff --numstat -z --no-renames --no-ext-diff --no-textconv` do H1 em `bin/forge-check:1538` e da marca em `bin/forge-fechar:1699`) seguido de `linhas_de_codigo` (`bin/forge_tamanho.py:23`), carregados do head revisado, num repositório descartável com `bin/a.py` de 400 linhas. Nenhuma prova bloqueante; ficam como registro do ataque.

## Sondas
- S1 · `.gitattributes` `* -diff` · espera: 151 · obtido: 151
- S2 · byte NUL no fim de `bin/a.py` · espera: 151 · obtido: 151
- S3 · `*.py binary` (macro `-diff -merge -text`) · espera: 151 · obtido: 151
- S4 · `*.py diff=cat` com `diff.cat.textconv` de 1 linha na config · espera: 400 (o `--no-textconv` ignora) · obtido: 400; com `diff.cat.binary true`: 151
- S5 · `*.py filter=f` (smudge de 1 linha) e `*.py eol=crlf text` · espera: 400 · obtido: 400 e 400 (o diff entre commits lê o blob)
- S6 · `git mv bin/r.py docs/r.md` (400 linhas) · espera: 400 removidas contadas · obtido: 400 (`--no-renames` separa apagar e criar)
- S7 · apagar `bin/k.py` binário · espera: falha fechada · obtido: 151 (passa só com a exceção do H1)
- S8 · link `bin/t.py -> ../docs/impl.md`, código de 400 linhas em `docs/impl.md` · espera: acima do teto · obtido: 1 (fora do delta; ver cartão C1)
- S9 · 400 linhas em `scripts/run.dat` e `bin/tool.txt` · espera: acima do teto · obtido: 0 (fora do delta; ver cartão C1)
- S10 · só mudança de modo em `bin/m.py` · espera: 0 · obtido: 0

## Detalhe dos achados
Nenhuma forma de atributo (`binary`, `-diff`, `diff=<driver>`, `textconv`, `filter`, `eol`, `text`) devolve menos que o real ou que o teto + 1 num arquivo de código: o que zera a contagem vira `-`, e o `-` agora passa do teto. Renome e arquivo apagado contam pelas linhas (S6, S7).

Sem achado no delta. O PR não afrouxa nada: o binário fora do código segue sem contar (`bin/forge_tamanho.py:29-30`, teste `tests/test_forge_tamanho.py:38`), e o falso positivo possível (apagar ou trocar um binário com extensão de código, S7) é falha fechada que a exceção do H1 resolve.

Nota sem efeito no controle: no `corte_do_intervalo` (`bin/forge-check:1562`), o arquivo binário acima do teto não tem `@@` no `-U0` e some do corte sugerido; a recusa sai igual (o total vem do numstat), só o texto do corte fica sem essa unidade.

Cartão fora do delta (G1.2; não volta a este PR):
- C1 (baixa) · tirar o código da lista de código escapa do H1, e isso não depende deste PR: um link `bin/t.py` aponta para código em `docs/` (conta 1 linha, S8), e um executável com extensão fora de `EXTENSOES_DE_CODIGO` (`bin/forge-check:1362-1364`), como `scripts/run.dat` ou `bin/tool.txt`, conta 0 (S9); o mesmo vale para um gitlink (submódulo) em pasta de executáveis. Caminho: o autor do item (agente do time) entrega mais que o teto sem dividir nem justificar; o review vê o arquivo, então o ganho é só furar a medida, não esconder o código. Correção mínima: em `e_codigo` (`bin/forge-check:1372`) ou no numstat, contar como código, por `LINHAS_SEM_CONTAGEM`, todo link (modo 120000) e gitlink (160000) e todo arquivo novo ou mudado em `PASTAS_DE_EXECUTAVEIS` (`bin/`, `scripts/`, `hooks/`, `.githooks/`, `templates/projeto/.githooks/`) qualquer que seja a extensão, salvo os `.md`. Esforço P. Dono: `forge:tech-lead`.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura estática, os testes do arquivo e sondas locais em repositório descartável em `$TMPDIR` (apagado ao fim). Lacuna: varredor de segredos e SAST fora do PATH (não instalados, `R-CUSTO`); o delta não traz credencial nem configuração.
