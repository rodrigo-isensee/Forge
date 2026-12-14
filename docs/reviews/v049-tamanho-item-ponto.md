---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-tamanho-item-ponto
commit: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (PARTES-PONTO-SOME-NA-LINHA, PR 1476)

Etapa E1.2107, brief v049-tech-lead-1114, head 5054eb9f, base e6d2e21b. Primeira rodada. Revisei a etapa do autor E1.2104, classe C, porque `bin/forge_tamanho.py` é protegido em DIA_A_DIA.

- ci: 5054eb9f812efebe67920b5f10bc519ecd3e7cf4 verde

## Achados
- A1 (recomendado) bin/forge_tamanho.py:209 · O item `..` vira `.` e `bin/..` vira `bin/.` na mensagem de recusa (sonda: `bin/z.py ..` dá `P1: . é glob, pasta...`). A recusa está certa, mas o nome na mensagem não é o que o autor escreveu. Sugestão: manter os pontos do fim como vieram (`item[:len(base)] + ponto`).

## Parecer
Aprovado. A função nova `sem_pontuacao_do_fim` (bin/forge_tamanho.py:204) mantém o ponto que é o item inteiro ou o último pedaço (`.`, `bin/.`). Assim a `chave_do_item` recusa esse item como pasta, quando antes ele sumia da linha sem erro. O ponto de frase depois de letra continua saindo. O PR faz o que o cartão pede, nem mais nem menos: 13 linhas de código num comportamento só, dentro do H1.

- Só recusa mais (DIA_A_DIA): a saída da função difere da antiga só quando ela devolve `base + "."` com `base` vazio ou terminado em `/`. O nome-base desse item é sempre `.`, então a `chave_do_item` dá None e o item é recusado. Na versão antiga, o mesmo item sumia (a chave não entrava no conjunto) ou acabava em `/` (recusado). O conjunto de chaves comparadas fica igual, e a linha que antes ficava vazia ("sem arquivos") agora é recusada pelo item. Fiz uma sonda diferencial com 200000 linhas aleatórias, comparando a versão da base com a do head: em 63025 delas os itens mudaram, e não houve nenhuma que a base recusava e o head aceita. O único chamador é `partes_com_arquivo_em_comum` (busca no repositório).
- Testes: `.` e `bin/.` entram no subTest de pasta, e o teste novo de pontuação cobre a frase, a crase e a pasta. Estavam vermelhos na base pelo commit 2f3dc9a6. Rodei `python3 -m unittest tests.test_forge_tamanho` no head: 74 testes, OK.
- Mutantes (`tests/mutantes/v049-tamanho-item-ponto.json`): a única guarda nova é a linha 208, que barra a volta do `re.sub` antigo, o `.` sozinho, a pontuação que não é ponto e o `pasta/.`. O `bin/forge-mutante` recusou rodar porque a carga da máquina (load1/nproc 1.00) passou do teto. Apliquei os quatro à mão, em Python com restauração no `finally`, e cada teste listado falhou: todos morreram. A `--cobertura --base e6d2e21` deu `coberta · bin/forge_tamanho.py:208`.
- Ferramentas: o `forge-check pr v049` não acusa `sem teste:`. A cerca estrutural e a conferência da catraca estão verdes no CI. O `catraca (espera rótulo)` pendente espera o parecer de segurança `afrouxa: não` (C8), que é de outro portão.
- Regras de leitura do `praticas.md` que alcançam o diff (nomes, tamanho, duplicação, regras com ID): nada a apontar além do A1. O PR tem critério de reversão e fragmento em `changelog.d/`. Os commits estão limpos, em Conventional Commits.
