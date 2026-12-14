---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-id-vazio
commit: e7ebc18614b5e97d51eb3c65287c3c890d15180c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2101, PR 1475, 1.ª rodada)

- ci: e7ebc18614b5e97d51eb3c65287c3c890d15180c verde

O run 49245147749 do head e7ebc186 terminou verde: suíte 10/10, teto de pulados, bateria (passos, python 3.14, verificações longas, suíte verde), instalação, catraca (conferência) e árvore já provada. Só `bateria (espera parecer)` segue pendente, à espera dos pareceres.

## Escopo conferido
Diff de f7e2ddec a e7ebc186, um commit só (`fix(ritmo)`), 6 arquivos.
- `bin/forge-ritmo:166`: a chave de duplicata de streaming usa o id só quando ele é texto não vazio (`isinstance(ident, str) and ident`). Com id vazio, a chave cai para a posição, e cada mensagem conta. O comentário da linha `:165` acompanha a mudança. Esta é a correção do achado recomendado do review do PR 1424 (`docs/reviews/v049-ritmo-aviso-limite.md`), sem nada além dele.
- Direção do efeito: com a correção, a função mede mais uso, nunca menos, e o aviso de limite sai mais cedo. Não afrouxa nenhuma regra, e a catraca passou.
- Teste: `AvisoLimiteConta.test_id_vazio_nao_e_duplicata` usa duas linhas com id `""` (usos 100 e 200) e espera `30% de 1000`. Ele exercita o comportamento pela saída do `forge ritmo`, não pelo texto da fonte.
- Mutantes declarados (`R-REVIEW`, guarda mudada): `tests/mutantes/v049-ritmo-id-vazio.json` tira o `and ident` da guarda `:166`, que é o código da base. Ele morre, o que prova que o teste fica vermelho na base. Nas specs `v049-ritmo-aviso-limite-2.json` e `-3.json`, só o `de` mudou, alinhado à linha nova; as duas guardas antigas da `:166` seguem mortas.
- Tamanho (H1): 2 linhas de código e um comportamento. Há fragmento em `changelog.d/v049-ritmo-id-vazio.md`, e o PR traz critério de reversão.
- `docs/engineering/praticas.md` não tem regra "decidida por: leitura" que alcance este diff.

## Provas locais (só o que o diff toca)
- `python3 -m unittest tests.test_ritmo.AvisoLimiteConta`: 9 testes, OK.
- `bin/forge-mutante` foi recusado pela carga da máquina (load1/nproc 1.00, teto 0.75). Apliquei à mão as três trocas da guarda `bin/forge-ritmo:166` (a spec nova e as duas alinhadas), uma por vez, cada uma com os seus testes declarados. Resultado: 3 de 3 mortos, cada `de` com uma ocorrência só e a árvore limpa no fim.
- `bin/forge-mutante --cobertura --base f7e2ddec`: `bin/forge-ritmo:166` coberta pelas três specs.

## Parecer
Aprovado no head e7ebc186. A guarda tem teste do ramo de falha e mutante morto, o CI está verde, e não há achado.
