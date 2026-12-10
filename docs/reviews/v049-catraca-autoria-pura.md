---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-catraca-autoria-pura
commit: 21a3eab95f3487131edb67773c727d0ef32b1219
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-08
---
# Review: v049 (E1.1050), PR 1338, PR-1 do desenho catraca-aprovado-forjado

Base `af1a0657`, head `21a3eab9`. Diff: `tests/catraca.py` (+36, `conferir_publicacao`, sem chamador), `tests/test_catraca_autoria.py` (novo, 25 testes), `tests/mutantes/v049-e1819-1.json`, `-2.json`, `-3.json` (19 mutantes) e `changelog.d/v049-catraca-autoria-pura.md`. 36 linhas de código, dentro do teto (H1). `_pareceres_e_espera` e `LINHA_DE_ESPERA` intactos: a função fica dormente, como o corte PR-1 pede.

## Achados
- A1 (recomendado) tests/catraca.py:2479 · `str(c["body"])` e o `c["id"]` de texto (linha 2476) dão `diverge` com comentário fora da forma, não `ValueError`; a CA2 manda forma errada a "rode de novo". Ambos dão rc 1 no PR-4, só a mensagem muda: trate no PR-4 (`body` não texto e `id` não int levantam).

## Sondas

## Decisão do autor: status de outro contexto dá `falta`
Concordo. A CA2 diz "sem status da dona no contexto: espera", e um status `parecer-qa` não é status do contexto `parecer-review`. Devolver `diverge` quebraria o PR legítimo: com o QA publicado e o review ainda por publicar, o tipo review ficaria vermelho em vez de esperar. O "contexto divergente" da CA2 continua dando defeito por onde ele de fato aparece: status do contexto certo cujo comentário traz outro `tipo:` ou outro texto (`test_a3_texto_de_qa_na_pasta_de_review_reprova`, e a igualdade de sha256 entre comentário e arquivo). `falta` não libera nada, porque é espera, e o merge segue bloqueado.

## Fidelidade ao desenho e à Emenda CA
- CA1: filtro pela conta dona (`fp.login`, em minúsculas) antes de escolher o mais novo por `(created_at, id)` (`fp.quando`, desempate pelo id), como o A1 do review do #1335 pediu (`test_a5_filtro_pela_conta_antes_de_escolher_o_mais_novo`). Status no sha do `commit:` (`origem`), `target_url` num comentário deste PR (grupo 4 e `html_url` igual), comentário da dona, sha256 da descrição = corpo relido = arquivo normalizado por `fp.normalizar`, e `commit`, `branch`, `tipo` e veredito iguais. A igualdade do sha256 cobre o frontmatter inteiro do comentário, `pedido:` incluso. Autor e committer nem entram (A4).
- "Ancestral do head e fora da base efetiva": no PR-1, o `commit:` precisa estar em `commits` do PR (a API lista só base..head), o que cobre a base trazida (`test_a2_commit_da_base_trazida_nao_conta`). A conferência por git fica para o PR-4, de ponta a ponta, como no desenho.
- CA2: três valores; `failure` mais novo, estado e descrição trocados, outro texto, outro PR, outra conta no comentário e comentário sumido dão `diverge`; forma errada dá `ValueError` (falha fechada). O A8 fica com o PR-2 e o PR-4, onde a leitura mora, como diz a tabela de cortes.
- CA5: pura, em `tests/catraca.py`, importa `normalizar`, `frontmatter`, `CONTEXTOS`, `DESCRICAO` e `URL_DO_COMENTARIO` pelo `fp` em vez de copiá-los; reaproveitável pelo P12.
- O contrato de entrada do PR-2 está no corpo do PR (`commits`, `statuses` por sha, `comentarios`).
- Mutantes repartidos em 3 specs (até 8 cada); o desenho listava só `-1.json`, e a divisão segue a regra de 8 por spec, sem mudar o escopo.

## Afrouxa?
Não. Acrescenta uma função sem chamador e testes; nada sai de `docs/regras/`, de `tests/config.json` nem de controle. O rótulo pedido é só pelo arquivo protegido (`tests/catraca.py` em `PROTEGIDOS`), e quem o aplica é o dono.

## Verificação
- ci: 21a3eab95f3487131edb67773c727d0ef32b1219 verde
- `gh pr checks 1338` no head: tudo `pass`, e `instalação (python 3.14)` também; pendentes só `bateria (espera parecer)` e `catraca (espera rótulo)`, que esperam o parecer e o rótulo do dono.
- `FORGE_SUITE_PROCS=1 python3 -m unittest tests.test_catraca_autoria`: 25 testes OK.
- `bin/forge-mutante` nas 3 specs: 19 de 19 morreram, rc 0. Os dois mutantes sobre `tests/catraca.py:2473` e o de `:2484` morrem por erro (a guarda tirada levanta onde o teste espera `diverge`), o que mata do mesmo jeito.
- `bin/forge-mutante --cobertura --base af1a0657`: rc 0, toda condição do diff coberta.
- `bin/forge-testes --listar` pede a suíte completa (`tests/catraca.py` sem mapa), e ela fica com o CI verde acima.

## Parecer
Aprovado no head `21a3eab9`. A função segue CA1, CA2 e CA5 e o corte PR-1 do desenho; a decisão de dar `falta` para status de outro contexto está certa pela CA2 e é a única que não trava o PR legítimo. O A1 é recomendado, para o PR-4.
