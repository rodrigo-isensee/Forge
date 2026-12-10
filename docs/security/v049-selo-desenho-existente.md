---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-selo-desenho-existente
commit: 04a261e569d95c25b073358d0d68720b9229697e
escopo: incremental
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 (selo que reconhece desenho existente, revalidação E1.1363)

Volta por delta. A rodada anterior (e98bc53a, sobre e9e60461) fica no git; aqui só o delta do domínio lido por `forge-check parecer delta`: `bin/forge-check` em e9e60461..04a261e5 (voltas E1.1332 e E1.1350). Fora do domínio no intervalo: os três JSON de mutantes e `tests/test_selo_desenho_existente.py` (lidos só para citar o teste que prova cada correção). Mutação oficial do head: `/root/.forge-contrib/mutante-1382.log`, 19 de 19 mortos.

- ci: 04a261e569d95c25b073358d0d68720b9229697e verde

Gatilhos: controle do Forge (selo do `brief selar`), leitura de arquivos do disco fora da branch (cópia principal e `RAIZES_DE_BRIEF`).

## Estado dos achados anteriores
- A1 (pasta de desenho por link): fechado. `bin/forge-check:10484-10485` pula a pasta cujo realpath não fica sob o realpath da base (`is_relative_to` por componente, não por prefixo de texto). Teste: `test_t6_pasta_de_desenho_que_e_link_para_fora_nao_e_lida`. Sonda local: link de `docs/arquitetura` para fora devolve lista vazia; `docs` inteiro como link para fora, também vazia; link de pasta para dentro do próprio repositório e raiz alcançada por link continuam lidos (sem falso positivo). A janela entre o realpath e o `listdir` exige escrita concorrente local na mesma conta: não explorável no modelo do selo.
- A2 (memória): fechado. `bin/forge-check:10508-10514` lê e testa um desenho por vez e guarda só o primeiro caminho por cartão (`primeiro`); o pico é um arquivo (teto de `_ler_regular`), não a soma.

## Retirada do guarda do próprio desenho (E1.1350)
`bin/forge-check:10510` deixou de pular `rel in proprios` antes da leitura. A premissa só reprova: tirar um filtro de dispensa não abre caminho de aprovação, só pode somar reprovação (falha fechada). O próprio desenho continua dispensado pelo filtro de nome na mesma linha, porque o caminho que o Entregar escreve está no texto do `## Entregar`, que entra em `citado` (`test_t3_o_entregar_que_regrava_o_proprio_desenho_nao_reprova`). Quando o próprio desenho chega a ser lido, passa pelo mesmo `_ler_regular` (sem seguir link no arquivo, só regular, com teto); nenhuma leitura nova fora das pastas já cobertas pelo A1.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do delta e sonda local com a biblioteca padrão; sem suíte nem mutação (o brief manda: a suíte é a do CI citado). Varredores de segredo e SAST não estão no PATH desta estação (lacuna registrada); o delta não traz credencial nem dependência nova.
