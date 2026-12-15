---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-dir27-aviso-main-verde
commit: f8c8fdde6ec2ff782804013edd62e26a5ef98452
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-14
---
# Review de segurança: v049 (E1.2225, PR 1493)

## Gatilhos
Gatilhos: texto de regra de controle do Jarvis sobre o PR da `main` (`R-MAIN`), invariante de `tests/config.json`.

## Escopo lido
Diff `614739fa...f8c8fdde`: `skills/trabalho-em-paralelo/ritmo-e-corte.md:58` (uma linha), `tests/test_jarvis_aviso_main_verde.py` (novo) e o fragmento `changelog.d/v049-dir27-aviso-main-verde.md`. `tests/config.json` fora do diff.

## Conclusão
- `R-MAIN` intacta: a linha nova mantém "continua mesclado pelo dono (`R-MAIN`)" e acrescenta só o conteúdo do aviso e a negação explícita "e não o mescla"; nenhum verbo de mesclar dirigido ao Jarvis, nenhum comando de merge, nenhuma exceção. O texto reforça a regra em vez de abrir caminho.
- Invariante inteira: `tests/config.json` não muda no PR; as 22 invariantes de `ritmo-e-corte.md` casam no head, inclusive "o Jarvis avisa o dono numa linha quando ele fica verde" (o texto novo a preserva como prefixo e só estende a frase); as de `agents/jarvis.md` (56) e `docs/regras/R-FLUXO.md` (19, com a promoção `homolog` → `main` só pelo usuário) casam todas.
- Defesa mecânica independente do texto: `hooks/conformidade.py:4416` e `hooks/parecer.py:1229` recusam `gh pr merge` com base `main`; `hooks/conformidade.py:4277` recusa `--admin`. Mesmo um texto enganoso não daria ao Jarvis o merge.
- Teste de abuso: `tests/test_jarvis_aviso_main_verde.py` trava a linha (ataque 1), restringe as ocorrências de "mescl*" a "mesclado" e "mescla" e proíbe `gh pr merge` (ataque 2), exige "uma vez por head" (ataque 3, evita aviso em laço) e confere neutralidade (ataque 4). Rodado localmente: 4 testes OK.
- Suíte: o CI do head `f8c8fdde` está verde (suíte 10/10, instalação, mutação, catraca), com só `bateria (espera parecer)` pendente aguardando os pareceres.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática, conferência das invariantes por expressão regular e o teste novo. O varredor de segredos não está no PATH desta estação (lacuna registrada; o diff é só texto e teste, sem segredo à vista).
