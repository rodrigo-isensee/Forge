---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-mutantes-teste-resolve
commit: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (PR 1616, specs de mutantes do lote 2a, E1.3055)

1ª rodada, diff b9d8ba9a..e590db9f: só JSON em `tests/mutantes/` (`impl-forge-check-a.json`, `lote-m8-mapa.json`, `v049-mescla-automatica-c3.json`, `vel-p1p10.json`) e o fragmento `changelog.d/v049-mutantes-teste-resolve.md`. Nada em `bin/`, `hooks/`, `.github/`, `docs/regras/` nem `tests/config.json`; `tests/mutantes/k164-mesma-base.json` igual à base. CI do head: suíte (10 partes), baterias, instalação, teto de pulados e a mutação das 4 specs do diff verdes; falta só a bateria que espera os pareceres.

- ci: e590db9fdea8a4ab021af8d9e4bde6e2c427b32a verde

Afrouxamento real: não. Cada mutante tocado passa a citar um teste que existe (os 6 nomes novos têm `def` em `tests/test_forge.py:7569`, `tests/test_pedido_fora.py:47`, `tests/test_testes_tocados.py:198` e `:1634`, `tests/test_fechar_automatico.py:366`, `tests/test_forge_mutante.py:192`); antes, o nome não resolvia e o mutante não era conferido. Nenhum mutante apagado, isento nem marcado equivalente; os `de`/`para` não mudaram. `forge-mutante --conferir --todas` nesta cópia: 4 linhas "teste declarado não resolve", todas da `k164-mesma-base.json` (fora deste PR, lote próprio).

## Gatilhos
Gatilhos: specs de mutantes de guardas do Forge (controle de qualidade das guardas de `bin/forge-check`, do mapa de testes tocados, do fechamento automático e da validação de spec)

## Achados

## Sondas

## Detalhe dos achados
Sem achado. O diff aumenta a conferência (mutantes que estavam sem teste válido voltam a ser mortos no CI, job de mutação das specs do diff verde) e não abre caminho de ataque: não há código executável novo, segredo, dependência nem workflow.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, `grep` dos nomes de teste, `forge-mutante --conferir --todas` local e o CI do head. O scanner de segredos, o de workflows e o SAST não estão no PATH (lacuna); o diff não traz segredo, dependência nem workflow.
