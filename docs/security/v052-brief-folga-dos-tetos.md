---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-brief-folga-dos-tetos
commit: af84483806dbc3bb9879db18248e3d8074f48b23
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052 E900.1293, PR 2031 (folga dos tetos no brief)

Lido: o diff inteiro de `01d3db6d1c4901a9d2d702d1fcd9833e11b581e0` a `af84483806dbc3bb9879db18248e3d8074f48b23` (8 arquivos).

- ci: af84483806dbc3bb9879db18248e3d8074f48b23 verde

Fora do verde fica só a `catraca`, que espera o rótulo do dono; a conferência dela passou. A parte 7 de 10 da suíte falhou na primeira tentativa porque um processo foi morto pelo sinal 9, com 344 testes sem execução; na segunda, no mesmo commit, passou.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_tamanho.py`)

afrouxamento real: não. Só muda o gerador do brief: ele ganha uma recusa e linhas de informação; o conferente e o selo não mudam.

## Achados
- A1 (recomendado) bin/forge_tamanho.py:225 · não explorável: fonte de tetos em JSON válido, mas de outra forma (lista no lugar de objeto), derruba o `brief gerar` com erro interno, reproduzido; a docstring promete seguir sem tetos. Nenhum brief sai. Correção: tratar forma inesperada como fonte ausente

## Sondas

## Detalhe dos achados
**A1.** Severidade informativa, esforço P, dono: o autor do PR. `ler_tetos` cobre a fonte ausente e o JSON quebrado, não o JSON de outra forma; o mesmo vale para item sem a chave do teto ou com teto que não é número. Só quem já escreve na base chega a isso, e o resultado é a falta do brief, nunca um brief indevido. No Forge, `tests/test_folga_dos_tetos.py` prende a forma das fontes.

O que foi conferido:

- **Selo e conferente.** Comparadas as definições de `bin/forge-check` nos dois commits: mudam só `montar_brief`, a constante `LINHA_SEM_BASH` e o texto de ajuda. Um brief de teste ainda incompleto, com e sem as linhas novas, foi reprovado pelo conferente pelos mesmos motivos, linha a linha, nos dois tipos de papel (com e sem Bash): as linhas novas não calam nenhuma recusa.
- **Recusa (`bin/forge-check:12592`).** Sai antes de montar qualquer linha, com código 1 e sem texto. Só acrescenta uma recusa às que já existiam, que seguem na mesma ordem.
- **Injeção de linha (`bin/forge_tamanho.py:200`, `:231`).** A linha da folga leva só o nome do arquivo e números. O nome precisa ser igual a um caminho formado por letras, dígitos, `_`, `.`, `/` e `-`: nome com quebra de linha ou crase não sai, e caractere de controle no texto da etapa não passa. O conteúdo do arquivo medido só é contado. Teto que não é número não chega ao texto.
- **Leitura.** O arquivo é lido do commit do Base-sha, com o sha antes do caminho: não vira opção do git nem alcança arquivo fora do commit. Texto de 2 MB na etapa foi varrido em 0,01 s.
- **Condição isenta por renomeação (`bin/forge-check:12591`, `:12748`).** É a mesma chamada com o mesmo argumento, que não muda no meio da função, lida uma vez. A retirada das provas de comando segue no mesmo lugar, presa pelas specs `tests/mutantes/v049-brief-papel-sem-bash.json` e `tests/mutantes/v052-brief-folga-dos-tetos.json`, verdes no CI. Sem perda de guarda.
- **Formas de commit.** A seção deixa de sair só para papel sem Bash; nenhuma checagem a lê (`bin/forge-check:9378`).

Testes do diff rodados nesta cópia: `tests/test_folga_dos_tetos.py` e `tests/test_brief_gerar_sem_bash.py`, 16 testes, todos passaram. Suíte e mutação: as do CI.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, comparação estrutural dos dois commits, sondas locais em repositório descartável e `gh pr checks`. Nenhuma varredura de segredo ou de dependência foi rodada à parte: o diff não toca dependência, workflow nem configuração com credencial.
