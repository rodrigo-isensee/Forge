---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ritmo-id-vazio
commit: e7ebc18614b5e97d51eb3c65287c3c890d15180c
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2103, PR 1475, E1.2098)

Escopo: `f7e2ddec..e7ebc186` (um commit): `bin/forge-ritmo:166` (chave de duplicata de `uso_da_janela`), `tests/test_ritmo.py` (`AvisoLimiteConta.test_id_vazio_nao_e_duplicata`), `tests/mutantes/v049-ritmo-id-vazio.json` (novo) e o `de` alinhado em `tests/mutantes/v049-ritmo-aviso-limite-2.json` e `-3.json`, mais o fragmento do changelog. 1.ª rodada, revisada numa cópia própria (`forge-copia clone --revisao`).

- ci: e7ebc18614b5e97d51eb3c65287c3c890d15180c verde

## Gatilhos
Gatilhos: nenhum item da lista do `R-SEGURANCA` (nenhum hook, workflow, regra nem caminho protegido); parecer pedido pelo brief por mexer no aviso de limite da conta.

## Achados

## Sondas

## Detalhe dos achados
**Pergunta do brief: a chave nova abre contagem dupla ou omissão que adie o aviso?** Não.
- Direção da mudança: id `""` deixa de cair na chave `("", requestId)`, onde a última linha sobrescrevia as anteriores, e passa à chave de posição `(arquivo, len(mensagens))`, única por linha. Como cada uso é soma de inteiros positivos (nunca negativo), a soma nova é maior ou igual à antiga: a mudança só pode antecipar o aviso, nunca adiá-lo.
- Colisão da chave de posição: `len(mensagens)` nunca decresce e cada chave de posição inserida o faz crescer, então duas chaves de posição do mesmo arquivo não coincidem; entre arquivos, o `Path` difere. Chave de id é `(str não vazio, str)` e a de posição é `(Path, int)`: tipos distintos, sem igualdade cruzada. Logo nenhuma linha sem id válido é sobrescrita (sem omissão).
- Sonda local (biblioteca padrão, HOME temporário): 300 rodadas aleatórias com 1 a 3 arquivos e ids misturados (`""`, `" "`, texto, `None`, número, lista) e `requestId` ausente ou repetido; `uso_da_janela` bateu em todas com o esperado (linha sem id em texto não vazio soma; id em texto vale a última da chave): 0 divergências.
- Contagem dupla (aviso antes da hora): se a sessão gravar pedaços de streaming com id `""`, eles agora somam, e o aviso pode vir cedo. É o lado seguro para um aviso e não dá a ninguém ganho: quem escreve em `~/.claude/projects` já é o próprio usuário. Não é achado.
- Fora do delta e sem caminho de ataque: id `" "` (só espaço) ainda marca duplicata e a última linha da chave vence; mexer nisso exige escrever nos arquivos de sessão do próprio usuário, que já controla o que o aviso lê. Não vira cartão.

**Teste e mutante:** `AvisoLimiteConta` (9 testes) passa no head; a troca do arquivo `tests/mutantes/v049-ritmo-id-vazio.json` aplicada numa cópia em scratchpad (sem bytecode) faz `test_id_vazio_nao_e_duplicata` falhar, então o teste mata o mutante. Os `de` alinhados nos dois arquivos de mutante anteriores batem com o texto novo de `bin/forge-ritmo:166` (uma ocorrência cada). `tests.test_forge.AntiDuplicacao` verde localmente.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão estática e sonda local com a biblioteca padrão; varredura de segredo não se aplica (o diff não traz configuração nem credencial). A suíte inteira é a do CI do PR 1475 no head.
