---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pesado-espera-relogio
commit: e22da1dc2fae24d38e02232f899855df1af715d4
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-03
---
# Review de segurança: v049 (PR 1162, espera do pesado pelo relógio), revalidação

Delta lido: `forge-check parecer delta` em `2fdbab2c..e22da1dc`; no domínio, `hooks/pesado.py` (`texto_do_c` reescrita, chamada com `originais`, `--check-hash-based-pycs`, docstring do limite dos flocks) e `tests/test_hooks_pesado.py`. A rodada anterior está no git (e9e2666f). E1.59.

**Afrouxa: não.** O delta só aumenta as formas pesadas. O corpus de legítimos do teste e as formas sem texto (`bash +c …`, `bash -C …`, `bash -- -c x`, `echo x; bash -c -`, `bash +o posix run.sh`) continuam leves (sondas em processo).

Gatilhos: hook de controle (hooks/pesado.py, R-TETO), analisador de comando

## Estado dos achados anteriores
- A1 fechado: `+o pipefail`, `+e`, `+O extglob` pesam (hooks/pesado.py:342, teste `test_casca_com_opcao_mais_ou_junta_antes_do_c_pesa`).
- A2 fechado: cada `o`/`O` da curta junta pula um argumento (`-eo`, `-euo`, `-euxo`, `-oO a b`, `-oc`, `-co`).
- A3 fechado: `texto_do_c(originais, …)` (hooks/pesado.py:366). `-C -c` pesa e `-C` sozinho segue leve.
- A4 fechado: depois do `c`, o texto é a primeira palavra que não é opção, ou a palavra depois de `--` (`-c --`, `-c -e`, `-c -o pipefail`, `-c --rcfile x`).
- A5 fechado: `--check-hash-based-pycs` entrou no conjunto (hooks/pesado.py:52).
- A6 fechado pela opção 1 da correção: a docstring (linhas 24-25) diz o limite real dos flocks sem prazo. O cartão do prazo nos flocks continua fora do delta.

## Achados
- A7 (bloqueante) hooks/pesado.py:342 · na texto_do_c nova, o "-" sozinho depois do c é devolvido como o texto, mas para o bash ele encerra as opções como "--": `bash -c - "bin/forge-mutante x.json"` roda o mutante e não pesa (S8)
- A8 (bloqueante) hooks/pesado.py:363 · explorável: S9. A opção do python com argumento só é reconhecida sozinha: na curta junta que termina em W ou X (`-bW ignore`, `-IX dev`, `-EsW ignore`) o argumento é lido como o script e o mutante roda sem a vez, a mesma classe do A2 na casca
- A9 (bloqueante) hooks/pesado.py:366 · explorável: S10. CASCAS compara o nome exato, sem o caminho que o ramo do python aceita (linha 361): `/bin/bash -c "bin/forge-mutante x.json"` e `/bin/sh -c …` não pesam

## Sondas
- S8 · pesado.pesado('bash -c - "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False
- S9 · pesado.pesado('python3 -bW ignore bin/forge-mutante tests/mutantes/x.json', PESADOS_DO_FORGE) e a forma `-IX dev` · espera: True · obtido: False
- S10 · pesado.pesado('/bin/bash -c "bin/forge-mutante tests/mutantes/x.json"', PESADOS_DO_FORGE) · espera: True · obtido: False

## Detalhe dos achados
As sondas rodaram em processo (`python3 -I`, `pesado.pesado` do head e22da1dc). O bash e o python da máquina confirmaram que cada forma roda o texto: `bash -c - 'echo RODOU'`, `python3 -bW ignore -c …`, `python3 -IX dev -c …` e `python3 -EsW ignore -c …` imprimiram RODOU. Quem chega lá é o mesmo agente da rodada anterior, que reescreve o comando depois do "tente de novo" (R-TETO). O que ele ganha: o mutante ou a suíte dirigida rodam sem a vez, com a máquina carregada. Severidade média nos três (controle de recurso contornado, sem segredo nem dado em jogo). Dono: autor do PR. Esforço P.

- **A7** (no delta). Correção mínima em `texto_do_c`: tratar `p == "-"` como `"--"` (devolver `j + 1` se já viu o `c`, senão None). A forma entra no teste das opções antes do `c`; `echo x; bash -c -` segue leve.
- **A8** (fora do delta, mesma família do A5). Correção mínima no laço da linha 362: a palavra da caixa original que começa com um só "-" e termina em `W` ou `X` (e não é `-c`/`-m`) pula também a palavra seguinte. `-Wignore` (argumento colado) continua uma palavra só. Vale cobrir junto a curta com `c` ou `m` no fim da junta (`-Ic`, `-Im`): hoje o laço para só em `-c`/`-m` exatos.
- **A9** (fora do delta). Correção mínima: comparar `os.path.basename(palavras[i])` com CASCAS, como o ramo do python já aceita o caminho. Entram no teste `/bin/bash -c …`, `/usr/bin/sh -c …` e `/bin/zsh -o pipefail -c …`.

Os achados novos vêm de uma varredura da família inteira (opções da casca e do python, o `-` sozinho, o caminho do interpretador) contra o corpus de legítimos; por isso entram todos nesta rodada.

**Corpo do PR:** ele ainda descreve só a E1.12 e não traz os ataques desta volta (S1 a S7) nem as formas novas. Para a segurança isso não bloqueia: o parecer vale pelo código e pelas sondas no head. O autor atualiza o corpo na próxima volta, junto com A7 a A9; quem confere o corpo é o `forge-check pr`.

## Riscos aceitos e ferramentas
Nenhum risco aceito.
- ci: head e22da1dc com checks pendentes no momento da leitura (bateria, instalação, catraca; `gh pr checks 1162` rc=8). Com o CI pendente eu não aprovaria; o parecer reprova por defeito provado.

A suíte não rodou nesta máquina (trabalho leve). O mutante não rodou porque o parecer já reprova. Ferramentas: leitura do delta e sondas em processo; gitleaks e semgrep não foram usados (sem segredo nem dependência no delta).
