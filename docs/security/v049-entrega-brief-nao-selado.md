---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-brief-nao-selado
commit: 74b9a6261e1fcc979f2c89199147459e6bd50761
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-13
---
# Review de segurança: v049-entrega-brief-nao-selado (E1.1878, PR 1434)

Diff do PR contra a `origin/develop`, no head 74b9a626 (depois de 44f0e0e4 e eeff0d72 só vieram merges da develop): `bin/forge-check` (a união de `--brief` e a conferência das sondas passam a exigir o par caminho e sha256 entre os selos do `## Histórico` do pedido), `bin/forge-testes`, o teste novo, a spec de mutantes, dois testes antigos ajustados e o fragmento do changelog. Sem workflow, dependência nem segredo. Primeira rodada: sem parecer anterior, li o diff inteiro.

Contagem por severidade: crítica 0, alta 0, média 0, baixa 0, informativa 2.

## Gatilhos
Gatilhos: controle do Forge que confere a entrega (o portão `forge-check entrega`), autenticidade do brief pelo selo.

## Leitura
- **Controle:** `bin/forge-check:4413` lê os selos do `## Histórico` do pedido (o arquivo da cópia do conferente, fora da branch do autor); `bin/forge-check:3404` reprova (`escopo: brief não selado`) e tira da união o brief cujo par (caminho resolvido, sha256 dos bytes lidos) não está entre eles; `bin/forge-check:5258` pula a sonda desse brief. O hash é do mesmo `bruto` de que sai o cabeçalho, nos dois pontos: não há janela entre ler e conferir.
- **Com `--brief`, o escopo não sai do Entregar** (`bin/forge-check:4188`: `declarado` só na forma sem `--brief`): o brief não selado não alarga o escopo por nenhum caminho; o que ele podia fazer era entrar na união e trazer sonda, e as duas saídas foram fechadas.

## Ataques do brief (todos sondados no head, pelo fixture do teste novo, repositório e pedido em pasta temporária)
1. **Sem selo, selo forjado ou de outro pedido:** sem a linha, rc 1 (`test_x3_brief_forjado_sem_selo_reprova`). Linha forjada com sha aleatório, rc 1. Selo gravado no Histórico de outro pedido (p2) e brief entregue em p1, rc 1 `não selado`. Linha com o sha certo fora do `## Histórico` (em `## Escopo`), rc 1. Sha em maiúsculas ou com texto depois, rc 1. Selo de outro nome com o mesmo conteúdo, rc 1. A linha forjada à mão no pedido com o sha certo não é escopo deste PR: a escrita da linha `brief selado` é barrada pelo hook `conformidade` (`hooks/conformidade.py:61`, `:2564`) e só o `brief selar` a grava.
2. **Alterado depois do selo:** rc 1 (`test_x3_brief_selado_e_depois_editado_reprova`). Atalho do sistema de arquivos com o nome selado apontando para um brief sem selo: resolve para o alvo, o par não casa, rc 1. Apelidos de caminho (`docs/briefs/./`, `sub/../`, caminho absoluto da raiz de briefs) resolvem para o mesmo `rel`, rc 1. Controle: brief editado e selado de novo vale pelo sha atual, rc 0.
3. **União:** selado mais não selado, rc 1 sem `união de 2 briefs` (teste do PR); três briefs com o não selado no meio, rc 1 sem `união de 3` nem `de 2`; a sonda do não selado não vira linha (`test_x3_sonda_do_brief_nao_selado_fica_de_fora`) e a do selado segue conferida (controle). Só com o não selado a entrega nunca cumpre (rc 1 em todos acima).

Mutantes de `tests/mutantes/v049-entrega-brief-nao-selado.json`: desligar a guarda de `:3404` mata três testes, a de `:5258` mata o teste da sonda; cobrem as duas linhas do controle.

## Achados

## Sondas

## Detalhe dos achados
Informativos, sem caminho de ataque (não vão ao bloco):
- O mesmo brief selado passado duas vezes sai `união de 2 briefs` (rc 0). Não há ganho: o conteúdo é o mesmo e selado. Cosmético, anterior ao PR.
- A confiança do controle está na integridade do `## Histórico` do pedido, que fica na cópia do conferente; o PR não muda quem o escreve.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Suíte: a prova é o CI do head (decisão do dono 13/12 15:56), todos os jobs concluídos e verdes, os de push na develop pulados.
- ci: 74b9a6261e1fcc979f2c89199147459e6bd50761 verde

Ferramentas: leitura estática do diff e sondas locais pelo fixture do teste novo (o arquivo do teste no head, 26 casos OK, os do PR mais as sondas acima). Sem varredura de segredo nem de dependência: o diff não traz segredo, dependência nem workflow.
