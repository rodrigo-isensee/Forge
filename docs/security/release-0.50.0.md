---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.50.0
branch: melhoria/v049-release-0500
commit: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-15
---
# Review de segurança: release-0.50.0 (E1.7), marca da 0.50.0 (PR 1544)

Revisado na cópia de revisão `forge-copia clone --revisao`, head a4b38727 sobre a base e0218fbe (merge do #1541), um commit só de marca na branch; depois dele, só os pareceres de QA (2d44cc43) e de review (160eeb49).

- ci: a4b38727d7f8195f2ef0cc2f2f61aa002f69b5c4 verde

Run 49687953303 (CI) no head a4b38727: suíte 10/10, instalação (python 3.14), bateria (passos, pareceres, verificações longas, python 3.14, suíte verde), mutação (lista e specs do diff), teto de pulados e árvore já provada em success; Catraca (run 49687953099) e Obsoletas em success; só os jobs de push na develop e a cobertura informativa pulados.

## Gatilhos
Gatilhos: nenhum (release: só a marca; nenhum arquivo protegido nem de controle tocado nesta branch).

## Achados
- A1 (recomendado) PR-1544-corpo:48 · Coluna "Declarado no PR" omite o R-CONFORMIDADE que o título de #1505 ([afrouxa-regra: R-SEGURANCA, R-CONFORMIDADE]) e o de #1512 ([afrouxa-regra: R-CONFORMIDADE]) declaram; #1512 aparece como "não afrouxa" (:55). Correção: só o corpo do PR, sem commit. Dono: tech-lead.

## O que foi conferido
- Só a marca: `git diff --stat e0218fbe a4b38727` dá 25 arquivos (30 inserções, 47 remoções): `.claude-plugin/plugin.json`, `dev/.claude-plugin/plugin.json`, `CHANGELOG.md` e 22 apagados em `changelog.d/`, que fica só com o `README.md`. Nenhum caminho casa com `PROTEGIDOS` nem `SENSIVEIS` (`tests/catraca.py:48`, `:53`), nem com `tests/config.json`, `hooks/` ou `docs/regras/`.
- Versões: as duas `"version"` passam de 0.49.9 a 0.50.0 e batem (`.claude-plugin/plugin.json:3`, `dev/.claude-plugin/plugin.json:3`).
- CHANGELOG: as 23 entradas de `[0.50.0] - 2026-12-15` (`CHANGELOG.md:7`) são, texto a texto, as 23 linhas dos 22 fragmentos apagados (diff ordenado vazio), cada uma na mesma seção (Adicionado, Alterado, Corrigido) do seu fragmento.
- Linhas inseridas sem forma de chave (busca por prefixos de token de forja, chave de nuvem e cabeçalho de chave privada: 0).
- Período: `git log --first-parent 80ee33d4..e0218fbe` dá os 23 merges: os 22 da tabela do corpo e o #1507 (pareceres da 0.49.9, sem fragmento).

## Regras afrouxadas (tabela do corpo, para o PR da main)
- Rótulos lidos com `gh pr view` nos 23 PRs: `afrouxa-regra` em 14 (#1497, #1499, #1500, #1501, #1505, #1509, #1511, #1512, #1513, #1531, #1532, #1533, #1534, #1536), os 14 da tabela; nenhum rotulado fora dela.
- Os 9 sem rótulo (#1502, #1504, #1506, #1507, #1535, #1537, #1538, #1539, #1541) não tocam `PROTEGIDOS`, `tests/config.json`, `hooks/` nem `docs/regras/`; #1502, #1504 e #1535 mexem só em `bin/` fora dos protegidos (`forge_disco.py`, `forge-fechar`, `forge-copia`, `forge-init`, `forge-testes`).
- IDs declarados nos títulos da leva: R-SEGURANCA (#1505), R-CONFORMIDADE (#1505, #1512, #1534, #1536) e LIMPEZA-AO-FIM-DO-ITEM (#1513). A tabela traz todos na união (R-CONFORMIDADE pelas linhas #1534 e #1536), logo o título do PR da main que sair dela não perde ID; o A1 é a fidelidade linha a linha.
- #1505, sobre o A1: o R-CONFORMIDADE do título corresponde à troca de asserções de testes existentes (`tests/test_achado_teto_doc.py`, `tests/test_jarvis_nucleo.py`) e das specs de `tests/mutantes/v048-nucleo-texto.json`, que seguem o texto movido para `R-REVIEW` pela decisão do dono de 14/12 23:38; a linha da tabela só cita o R-SEGURANCA.
- #1512, sobre o A1: o diff de `tests/catraca.py` (merge 23943406) só acrescenta a exigência da publicação para o parecer que aprova (falta é espera, divergência e leitura falha são defeito, sem `--publicacoes` falha fechada); aperta, como a tabela diz, mas o título carrega a marca de R-CONFORMIDADE que a coluna "Declarado" não mostra.
- A leitura do diff de cada PR contra a `main` é da E2.1/E2.4, como o corpo diz; aqui, só os rotulados que tocam protegidos com afirmação "nenhuma" lidos por amostra (#1497, #1509, #1512, #1532), sem afrouxamento escondido.

Esta marca não afrouxa nada (frase do corpo confirmada pelo diff).

## Detalhe dos achados
A1 · evidência: corpo do PR 1544, linhas 48 e 55 da tabela "Regras afrouxadas desde a 0.49.9", contra os títulos de #1505 e #1512 (`gh pr view <n> --json title`) · caminho de ataque: nenhum técnico; o risco é de governança, o dono lê na tabela do PR da main (E3.2) que #1512 "não afrouxa" e não vê o R-CONFORMIDADE de #1505 · severidade: baixa · correção mínima: na coluna "Declarado no PR", #1505 passa a "afrouxa R-SEGURANCA e R-CONFORMIDADE (título)" e #1512 a "R-CONFORMIDADE no título; corpo: não afrouxa", e o "Afrouxou de fato" de #1505 cita as asserções de testes trocadas · esforço: P · dono: tech-lead (edição do corpo; o Revisar-sha não muda).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: git e gh na cópia de revisão. Lacuna: `gitleaks`, `zizmor` e `actionlint` não estão no PATH; as 30 linhas inseridas foram lidas à mão. Sem suíte local: release sem código, a suíte inteira é a do CI acima.
