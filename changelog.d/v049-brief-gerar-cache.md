### Alterado
- forge-check brief gerar: as conferidas do K-166 se calculam uma vez por conteúdo do pedido na chamada (cache de bin/forge_check_brief_cache.py), e o --gravar relê o pedido antes de gravar: etapa do lote conferida no meio recusa tudo, nada gravado (BRIEF-GERAR-LENTO, E1.2185); a catraca passa a proteger os módulos `bin/forge_check_*`, onde o K-166 do gerar agora decide
