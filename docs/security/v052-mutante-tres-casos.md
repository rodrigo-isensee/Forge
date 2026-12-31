---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-mutante-tres-casos
commit: dc247823bbea276634492998465e4b4d322b10d4
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, três casos da ferramenta de mutação (PR 2027, E900.1361, volta 4)

Resumo: A4 e A5 estão fechados. O que mudou desde a última leitura é um aviso no stderr: nada do que é aceito ou recusado mudou, e seguir o aviso não tira condição sem justificativa.

- ci: dc247823bbea276634492998465e4b4d322b10d4 verde
- afrouxamento real: sim · os três casos da decisão do dono de 30/12, item 1, deixam de reprovar; o risco é uma justificativa enganosa passar na conferência automática, e o review humano do diff segue como barreira. O aviso desta volta não afrouxa nada.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge-mutante`, lido também pela catraca)

## Achados

## Sondas

## Detalhe dos achados
**Delta lido.** De `763573de31236a3b4c4b1ccb573525c8e4f5146d` a `2fd6885f5a5d21b5a3af2e25e69fa8acbc48bb29`: no domínio, só `bin/forge-mutante`, linhas 1067 a 1070. O bloco novo só escreve no stderr; não altera a saída padrão, o código de saída nem a decisão da linha 1072. O nome do arquivo sai sem caractere de controle. A leitura anterior, de `5d76ee3745eb7f5d1575cf4d73dbfc073bf6b916` a `763573de31236a3b4c4b1ccb573525c8e4f5146d`, não teve achado.

**Merge da develop.** O head `dc247823bbea276634492998465e4b4d322b10d4` traz a develop `7b8e773c2ca6d9a7f1e3442189a0a554fe9bdb72`. O diff do PR contra a develop é o mesmo de antes do merge (patch-id igual), e o merge não tocou `bin/forge-mutante`.

**A4 fechado, A5 fechado.** `bin/forge-mutante`, linhas 961 a 974 e 1065 e 1066, commit 4b1e81dd1. As sondas S1 a S3 da volta 2 saem `apagada`, com saída 1. Teste: `test_nome_curto_repetido_na_duvida_de_qual_saiu_nao_aceita_isenta`. Os legítimos seguem isentos: `test_nome_curto_sem_duvida_de_qual_saiu_segue_aceitando_a_isenta`.

**O aviso não ensina a contornar.** Segui os dois conselhos em repositórios descartáveis:
- Outra cópia mudou, em dois PRs: o primeiro, só com a mudança, passa. No segundo, a remoção sem isenta e a remoção com a isenta da cópia que ficou dão saída 1; só a isenta da cópia que saiu dá saída 0.
- Cópias iguais, diferenciadas antes pelo corpo: o mesmo resultado nos três casos.
- Diferenciar trocando a própria condição, ou tirando-a já no primeiro PR, dá saída 1.

Separar a mudança só desfaz a dúvida de qual cópia saiu; a exigência continua. O teste novo prende o texto do aviso e os casos em que ele não sai, e a spec `tests/mutantes/v052-mutante-tres-casos.json` cobre as duas partes da condição.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodado em `2fd6885f5a5d21b5a3af2e25e69fa8acbc48bb29`, antes do merge: `tests/test_mutante_tres_casos.py`, 16 testes verdes; a suíte e a mutação são as do CI no head. Lacuna: `gitleaks` não foi usado; o delta foi lido e não traz segredo.
