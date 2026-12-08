---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-proximo-depende-release
commit: 369840837c29c82e6e27a8dd7036155c2ec52871
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (E1.1026, PR 1332, lote 103 item A1)

Gatilhos: controle do Forge (bin/forge-check, arquivo protegido)

## Resumo
Delta lido (`origin/develop...36984083`): `bin/forge-check` (+7/-2: constante `PUXADAS_DA_MARCA` em 9318 e a origem da marca em 9737-9740), `tests/test_proximo.py` (classe `ProximoDependeDaRelease`, 6 testes), `tests/mutantes/v049-proximo-depende-release.json` (3 mutantes) e o fragmento do changelog.

O alívio só vale quando o `id` do pedido casa inteiro com `RELEASE_COMO_PEDIDO` (`fullmatch`, 9738) e só para o primeiro ID do `Depende de:`; as outras dependências e os pedidos comuns seguem exigindo Pronto (9740). A origem fora das colunas puxadas (sem cartão, Entrada, Pronto para fazer, Bloqueado, cartão de outro pedido) segue bloqueando.

Superfície: `proximo` é consultivo. Sai com rc 0 sempre (`cmd_proximo` devolve `linhas, 0`), nenhum hook nem portão lê a linha `proximo: bloqueio:` (o `conformidade.json` só o lista como comando somente leitura), e o texto impresso continua passando por `nome_seguro`/`sem_controle`. Não há escrita, rede, subprocesso novo nem leitura de arquivo nova.

Decisão do autor revisada (origem = primeiro ID do `Depende de:`): aceitável. Quem reordenasse o `Depende de:` de uma marca, ou pusesse `id: release-<n>.<n>.<n>` no frontmatter de um pedido comum, só mudaria um aviso consultivo. Esse texto é escrito pelo próprio coordenador, no mesmo domínio de confiança, e não abre portão nenhum. Não há caminho de ataque com ganho, então não vira achado.

Provas: os 6 testes da classe passam localmente (um por vez, `FORGE_SUITE_PROCS=1`), e `forge-mutante` em 36984083 mata os 3 mutantes de `tests/mutantes/v049-proximo-depende-release.json`: a guarda do `fullmatch` (`bin/forge-check:9738`), a da origem só (9740) e a de Em andamento em `PUXADAS_DA_MARCA` (9318). O CI do head tem a suíte (10 partes), a instalação e a catraca verdes. O único check pendente é `bateria (espera parecer)`, que espera este parecer.

## Achados

## Sondas

## Detalhe dos achados
Sem achado de segurança. Fica para o `tech-lead`, por ser estilo: `tests/test_proximo.py:552` perdeu o espaço depois do `=` em `IMPLEMENTAR =`.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura do diff, os testes da classe e `forge-mutante`. Nenhum segredo nem dependência no delta, então não rodei varredura de segredos nem de dependências.
