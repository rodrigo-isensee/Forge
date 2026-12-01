---
tipo: revisao-seguranca
contrato: 1
pedido: v048
branch: melhoria/v048-bp15-p2-flags
commit: 9544fac208e85087201c60f85e36a7e1ac9c4218
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-01
---
# Review de segurança: v048 (E14.1122, PR 1110, BP15 P2 inventário de feature flags)

Gatilhos: nenhum (texto de modelo de projeto e de skill, teste estrutural, fragmento de changelog e uma entrada na lista de testes de `bin/forge-testes`; sem hook, controle, CI, segredo nem dado pessoal).

## Escopo lido
Diff `37048f5a...9544fac2` inteiro: `templates/projeto/docs/engineering/feature-flags.md:1-22` (novo), `templates/projeto/docs/engineering/praticas.md:32`, `skills/engineering-practices/SKILL.md:40,53-54`, `tests/test_modelo_flags.py:1-54` (novo), `bin/forge-testes:191`, `changelog.d/v048-bp15-p2-flags.md:1-2`.

- ci: 9544fac208e85087201c60f85e36a7e1ac9c4218 verde

## Conclusão
- Valor padrão seguro na falha: `feature-flags.md:6` fixa o padrão desligado (sem configuração, o comportamento anterior) e `feature-flags.md:7` manda toda avaliação devolver o valor padrão passado quando a leitura falha (arquivo ausente, chave desconhecida, valor inválido), com a falha no log e sem derrubar a requisição. Falha fechada no sentido certo: leitura quebrada não liga comportamento novo. Provado pelo teste `tests/test_modelo_flags.py:27-32` (rodado localmente: 5 testes, OK).
- Custo (`R-CUSTO`): `feature-flags.md:8` limita a origem do valor a configuração versionada ou variável de ambiente lida na partida e põe serviço de flag hospedado fora, salvo ADR do projeto, citando custo e dado de usuário em terceiro. Nada pago vira padrão.
- Neutralidade (`R-NEUTRO`): o modelo não cita biblioteca, linguagem nem serviço; o mecanismo de leitura fica no `pronto.md` da stack (ADR 0001). `tests/test_modelo_flags.py:47-51` barra doze nomes conhecidos de biblioteca e serviço de flag nos três arquivos; o teste `Neutralidade` (`tests/test_forge.py`) rodou verde localmente.
- `bin/forge-testes:191` só inclui o teste novo no grupo de conteúdo; não muda seleção de comando, entrada nem permissão.
- Sem superfície executável nova; varredura de segredos sem ferramenta no PATH, diff de 83 linhas lido à mão, sem credencial.

## Achados
- A1 (recomendado) templates/projeto/docs/engineering/feature-flags.md:17 · o tipo `permissão` não diz que a flag não substitui a autorização: sem isso, o projeto pode avaliá-la no navegador e um usuário fora do grupo a liga na própria máquina. Uma frase: avaliada no servidor, e a autorização continua checada lá.

## Detalhe dos achados
A1. Evidência: `templates/projeto/docs/engineering/feature-flags.md:17` ("`permissão`: libera o comportamento só para um grupo"). Caminho de ataque: o projeto copia o modelo e cria uma flag `permissão` avaliada no cliente (configuração entregue ao navegador ou ao app); um usuário autenticado fora do grupo altera o valor local ou chama direto a rota que a flag só escondia na tela, e usa a função restrita. Severidade: baixa (orientação de modelo; o dano depende de o projeto tratar a flag como controle de acesso). Correção mínima: completar a linha 17 com "avaliada no servidor; não substitui a checagem de autorização, que continua na rota". Esforço: P. Dono: o autor do PR (dono do modelo de projeto).

## Riscos aceitos e ferramentas
Sem riscos aceitos. Ferramentas: leitura do diff, `grep`, `python3 -m unittest tests.test_modelo_flags` (5 OK) e o teste de neutralidade (6 OK); varredor de segredos e SAST ausentes no PATH (lacuna registrada; irrelevantes para texto de modelo). CI do PR conferido no head `9544fac2` com `gh pr checks 1110`: tudo verde, fora `bateria (espera parecer)`, que espera os pareceres.
