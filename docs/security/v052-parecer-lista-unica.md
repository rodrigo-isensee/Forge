---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-parecer-lista-unica
commit: 193f1a91d8682851e83a6155c5fd2cbcd9165b59
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-31
---
# Review de segurança: v052, lista única do que é parecer (E900.1556, PR 2065)

**Veredito:** aprovado, sem achado. Nos casos comparados, nada que a base recusava passou a ser aceito no head novo.

afrouxamento real: não. O head anterior (`2e87e62ab`) tinha um, estreito, que o parecer anterior não viu; o head novo o fechou.

Gatilhos: controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`, `hooks/conformidade.py`).

- ci: 193f1a91d8682851e83a6155c5fd2cbcd9165b59 verde

## Achados

## Sondas

## Rodada 1 (`2e87e62ab`), corrigida
O que segue valendo, da base `e7d32572851e56fab975df0e59b2355de2c3fe71` contra aquele head; o delta não toca estes pontos:
- **À frente do remoto** (`bin/forge-check:9949`): 4170 casos, 700 aceitos na base e 540 no head, nenhum novo.
- **Listas do hook `conformidade`:** mesmo conteúdo; o teste falha se divergirem.
- **Aceite do usuário:** a pasta segue fora do que é parecer, com a mesma política no hook.
- **Módulo ausente:** o `forge-check` para com código 2, sem aceitar nada.

O que o parecer anterior dizia e não valia:
- **"Toda diferença entre a base e o head é recusa nova"** e **"não cria nenhum" caso:** falso. Na etapa `merge-integracao`, sem `--desde`, um caso estreito de arquivo que não é parecer deixava de ser cobrado pelo escopo. Só a etapa `codigo` tinha sido comparada; as outras foram lidas, e a leitura não viu isso. O review achou.
- **"A única diferença é o objetivo do PR":** valia só para a etapa `codigo`.

## Rodada 2 (`2e87e62ab..193f1a91d`)
O delta muda um trecho do `bin/forge-check` (4829-4838), o fragmento do changelog, duas specs de mutação e um módulo de teste. A remoção com registro de autoria volta a ser lida antes do ramo da integração, e só o que o `e_parecer` aceita sai como parecer do papel.

Comparação por arquivo, com o código de cada árvore e a mesma entrada: 552 arquivos (12 pastas; novo, com acréscimo, com remoção e apagado; três textos; três modos; registro ausente, do papel certo e de outro papel) em 171 rodadas. As rodadas cobrem as seis etapas, com e sem `--desde`, com e sem brief que declare, com e sem parecer conferido, e a `merge-integracao` com e sem os pareceres aprovados e já integrada.

| Comparação | Vereditos | Aceite novo | Entrega que reprovava e passa |
|---|---|---|---|
| Base contra o head anterior | 94392 | 4, o mesmo arquivo em 4 rodadas da `merge-integracao` | 0 |
| Base contra o head novo | 94392 | 0 | 0 |

- **A comparação enxerga o defeito:** ela reproduz o afrouxamento no head anterior e não o acha no novo.
- **O que mudou da base para o head novo:** 1980 vereditos passam a reprovar, 1980 passam a pedir conferência e 2629 mudam só o texto, aceitos antes e agora.
- **Resto antigo:** sem brief que o declare, o arquivo de `ameacas/` com linha `parecer:` ou modo executável e o de pasta de nome parecido ou modelo `_*` não saem mais como parecer do papel em nenhuma etapa.
- **Testes:** uma asserção mudou de lado, de aceito para recusado, que é o conserto. O teste novo fixa 13 casos nas seis etapas (`tests/test_conferencia_dois_pedidos.py:1326`).

## Limites
Fora do delta, a conferência da entrega mantém limites que já existiam na base, sem mudança aqui. Em parte das rodadas da `merge-integracao`, o resultado dos pareceres da integração foi fixado pela comparação; nas demais, é o real.

## CI e testes
Lido antes de concluir, no head novo: as 10 partes da suíte, a instalação, a conferência da catraca e as quatro specs de mutação do diff verdes; pendentes só os três status que esperam este parecer ou o rótulo (`pareceres`, `bateria (espera parecer)`, `catraca (espera rótulo)`). Aqui rodaram os dois módulos de teste ligados ao delta: 132 testes, verdes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código, a comparação acima e os testes citados.
