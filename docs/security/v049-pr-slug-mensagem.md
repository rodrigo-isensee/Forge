---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-pr-slug-mensagem
commit: b34935bec429e62c1891909f73faad3635f6c47a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: v049 (E1.2367, PR 1532)

Escopo: o `pedido:` do frontmatter de um arquivo de parecer que entra na linha "sem parecer" do `forge-check pr` (bin/forge-check:2379 e :2383) e a ajuda do argumento (bin/forge-check:13376). Diff lido: 4f67ac18..b34935be.

Gatilhos: controle do Forge (bin/forge-check).

- ci: b34935bec429e62c1891909f73faad3635f6c47a verde

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O que foi conferido:

- **Forja de linha (B4/E7):** o valor vem de `ler_frontmatter` (uma linha física, cortada no `\n`) e sai só por `nome_seguro` (bin/forge-check:2807): aspas e barra pelo JSON, C0, DEL, C1, Cf, Zl e Zp como `\uXXXX`. Sondas locais, arquivo `docs/reviews/alvo.md` com `pedido:` hostil e `forge-check pr alvo --base develop`: CR, ESC, DEL, NEL, U+2028, U+202E, U+200B e aspas saem escapados, uma linha só com a dica, nenhum caractere de controle na saída, sem Traceback.
- **Veredito:** a dica só concatena texto ao `motivo` do `ausente` (bin/forge-check:2383); `achados` continua vazio e o rc fica 1 em todas as sondas; com `--previo` vai ao stderr como aviso, como antes. Nada da dica entra na conferência, no `exigidos` nem no resultado gravado.
- **Gatilho da dica:** exige `campos` lido, `pedido:` não vazio e diferente do pedido pedido, e o nome do arquivo igual ao argumento; arquivo sem frontmatter ou sem `pedido:` não a traz (teste `test_arquivo_sem_pedido_ou_sem_frontmatter_nao_traz_a_dica`).
- **Observações sem caminho de ataque (não são achado):** o valor sai entre aspas duplas do JSON, que não são aspas de shell (`"$(...)"` sai literal): só vira comando se alguém colar a dica num shell, e quem grava o arquivo já controla a branch; o tamanho não tem teto (200 000 caracteres saem numa linha), limitado pelo próprio arquivo do repositório.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais sobre a classe de teste do PR (biblioteca padrão). CI do Revisar-sha lido por `gh` (check-runs do sha, todos concluídos e verdes; os pulados são os de push na develop). Sem varredura de segredo ou de dependência: o diff não toca dependência nem configuração.
