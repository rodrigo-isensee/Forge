---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.51.1
branch: melhoria/release-0.51.1
commit: be6c4a0480fb10ed7af41774134a60caabc7d30c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: leva da 0.51.1 contra a main (release-0.51.1 E2.4, PR 1933)

**Aprovado, sem achados.** Lido o diff de `bin/`, `hooks/`, `scripts/`, `tests/catraca.py`, `agents/`, `skills/` e dos modelos, de origin/main (78345b8ff3bdad8e233e17867d6853b8a7892afb) até o `commit:`, mais a marca, as notas e o corpo do PR. Os 34 PRs da leva têm parecer de segurança próprio, todos aprovados; aqui se julga o conjunto.

- ci: be6c4a0480fb10ed7af41774134a60caabc7d30c verde

afrouxamento real: não. Nenhuma recusa sai. Os dois aceites novos seguem conferidos: o head que faltava na cópia passa pela mesma conferência de antes (#1910), e o salvamento aceita só o valor exato que o clone grava, com os hooks anulados (#1944). Workflows, `.githooks/`, `docs/regras/`, `hooks/conformidade.json` e `tests/config.json` não mudam.

## Gatilhos
Gatilhos: hooks (`hooks/conformidade.py`, `hooks/_comum.py`, `hooks/salvar.py`, `hooks/doutor.py`), controles do Forge (`tests/catraca.py`, `bin/forge-check`, `bin/forge_pareceres.py`), etapa que apaga cópias (`bin/forge-copia`).

## Achados

## Sondas

## Regras afrouxadas da versão
Nenhuma. As linhas `afrouxamento real:` de review, QA e segurança dos 34 PRs dizem que não, como o corpo afirma.

| PR | O que é | Ordem do dono | O corpo do PR 1933 declara certo? |
|---|---|---|---|
| #1904 | Exceção `R-QA` declarada, sem afrouxamento: as duas comparações por caractere apagadas não têm mutante, e a função que as substitui tem | dada só para o título do #1904; na promoção e no PR da main, aguarda a palavra dele | sim: diz o que saiu, por que a catraca não a dispensa e que a palavra do dono ainda falta |

Essa exceção não conta aqui como aceita nem como falta. A catraca desta versão, rodada aqui contra a main, dá as oito violações e os cinco testes que o corpo lista: as seis da catraca da base mais `hooks/_autoria.py` e `bin/forge-mutante`.

## Como os PRs se juntam
Pela leitura do código, salvo onde digo que houve sonda.

- **Hooks ligados na cópia (#1944) e limpeza (#1921, #1938):** a limpeza aceita só o valor exato que o clone grava, e o git dela anula os hooks.
  - Sonda: um clone com 12 hooks de isca, interrompido na troca de nome com um arquivo novo dentro, voltou ao nome com o arquivo. Limpo, saiu na passada seguinte. Nenhum hook rodou.
  - Sonda: a worktree de um repositório principal com os hooks ligados voltou ao nome com o arquivo novo e, limpa, saiu pelo `limpar`, também sem rodar hook. No commit comum, a isca dispara.
- **União de blocos (#1903, #1914, #1926) e limpeza:** a união só lê a fonte e compara antes de unir. A pasta de descarte não serve de cópia irmã, e a união não dá a marca de confiança às dependências.
- **Rede e pareceres (#1902, #1910):** a busca do head que falta usa a rede do usuário e do ambiente, sem os hooks da cópia, e quem decide é o sha.
  - Sonda: com hooks, proxy e verificação de certificado mudados na config da cópia, o head só de parecer foi aceito, o que traz código foi recusado e nenhum hook rodou.
- **Hook (#1904, #1922):** um reconhece mais formas do nome da ferramenta, com o padrão preparado uma vez por palavra. O outro recusa quando o prazo vence. Se o custo crescer, o resultado é recusa, não liberação.
- **Catraca (#1897, #1915, #1935):** a lista de protegidos só cresce, e a regra nova só acrescenta recusa. O `bin/forge-mutante`, que a regra nova carrega, passa a ser protegido na mesma versão.
- **Pasta da máquina (#1907, #1915):** as duas gravações usam arquivos e travas separados, e nenhum controle as lê ainda.

## Notas e texto público
O `CHANGELOG.md` e o corpo do PR 1933 não descrevem ponto aberto nem ensinam a contornar controle. A marca muda só versão, `CHANGELOG.md` e fragmentos.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Segredos:** nenhuma ocorrência das formas comuns de token e de chave privada nos commits da leva.
- **Lacuna:** as ferramentas de segredos, de dependências, de análise estática e de workflow não estão no PATH.
- **Não verificado:** suíte e mutação à mão (valem as do CI, run 52481836758), a limpeza numa pasta real de cópias, a busca contra o servidor real e a atualização de ponta a ponta entre as versões.
