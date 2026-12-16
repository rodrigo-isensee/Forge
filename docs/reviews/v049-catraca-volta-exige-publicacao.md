---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-volta-exige-publicacao
commit: 8ee658d17c4881986130145e7abb7da456bf0e47
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-15
---
# Review: v049 (PR 1512, catraca exige a publicação da dona do parecer que aprova, E1.2336)

Revisado o diff `265e408f7..8ee658d17` (7 arquivos; código só em `tests/catraca.py`, cerca de 70 linhas, dentro do teto H1), por instância diferente da autora.

## Achados
- A1 (recomendado) .github/workflows/ci.yml:743 · os comentários das linhas 677 e 743 dizem que até o PR-4 o script não lê o JSON; este PR é o PR-4 e eles ficam falsos depois do merge. Atualizar na próxima mudança do workflow (parecer do devops).
- A2 (recomendado) tests/catraca.py:2458 · a docstring de `conferir_publicacao` diz que ela está "ainda sem chamador"; agora `publicacao_dos_aprovados` a chama no modo pareceres. Mesmo texto velho em tests/test_catraca_autoria.py:2 e :198 (marcas expectedFailure já tiradas).

## Sondas

## Parecer
Aprovado. Faz o que o cartão pede (PR-4 do desenho, ADR 0019 emenda CA), sem mais: o modo `pareceres` passa a conferir, para cada último parecer que aprova, a publicação pela dona (conta do `BASE_REPO`). Lido:

- `_pareceres_e_espera`: `falta` soma à espera; `diverge`, leitura falha e PR fora da forma são defeito; o booleano `(so_espera or not viol) and not defeitos` faz o defeito prevalecer e mantém defeito do arquivo como defeito (conferi as quatro combinações). A parte do arquivo foi só extraída para `_pareceres_do_arquivo`, sem mudança de lógica.
- Falha fechada: sem `--publicacoes`, arquivo ausente, vazio, truncado, aninhado demais ou fora da forma vira rc 1 com mensagem, sem traceback; só pesa quando há parecer que aprova (reprovados seguem o veredito do arquivo sem ler o JSON).
- Fork segue recusado antes da conferência; promoção segue fora (retorno cedo sem aprovados).
- Transição segura: o job roda o script da base e só passa o JSON se ele declara a opção, então este PR não se trava a si mesmo; a exigência vale a partir do primeiro PR depois do merge, como o PR declara em "O que não foi verificado".
- Testes: casos de ponta a ponta A1 a A8 e os controles legítimos em `tests/test_catraca_autoria.py`; os casos antigos de `tests/test_catraca.py` passam o JSON legítimo para seguirem provando o arquivo. Subprocesso com env de lista positiva e `-I`. Rodei `python3 -m unittest tests.test_catraca_autoria`: 54 testes, OK.
- Guardas do diff: um mutante por guarda em `tests/mutantes/v049-e1819-5.json` e `-6.json` (mais as guardas de `conferir_publicacao` em `-4.json`); os três jobs `mutação (specs do diff)` verdes no CI do Revisar-sha, sem refazer.
- Critério de reversão mensurável no texto do PR; fragmento novo em `changelog.d/`, `CHANGELOG.md` intocado.

Os dois achados são texto de comentário desatualizado, sem efeito no comportamento: viram cartão.

- ci: 8ee658d17c4881986130145e7abb7da456bf0e47 verde
run 49553167499 (bateria, suítes 1 a 10, instalação, mutação) e 49553167393 (catraca) verdes; pendentes só `bateria` e `catraca`, que esperam parecer e rótulo.
