---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-esperar-a-vez-unica
commit: b4344bc9b4a7d8618b54e24917ee1f23e02a2741
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-20
---
# Review: v049 (E1.3103, PR 1622, item E1.3080)

- ci: b4344bc9b4a7d8618b54e24917ee1f23e02a2741 verde

## Achados
- A1 (recomendado) .githooks/pre-push:585 · a função afetados recusa o plano dirigido com bin/forge-testes ou bin/forge_apoio_testes.py como link, mas o forge-testes agora também executa bin/forge_semaforo.py na carga (inclusive no --listar); para manter a mesma regra, incluir [ ! -L bin/forge_semaforo.py ] (parecer da segurança decide).

## Parecer
Aprovado no head b4344bc9. Sem afrouxamento real: nenhuma guarda some, a do forge-testes passa a viver uma vez só em bin/forge_semaforo.py, com os mesmos testes de comportamento.

O que muda: o `bin/forge-testes` apaga a cópia de `esperar_a_vez` e passa a chamar `forge_semaforo.esperar_a_vez(raiz, raiz)` por `pedir_a_vez`, que só decide a política (avisar ou não). Faz o que o E1.3080 pede, nem mais.

Conferido:
- Espera e aviso iguais: hook lido de `raiz/hooks/pesado.py`, cwd em `raiz`, `-s -E`, stdout descartado, teto `FORGE_SEMAFORO_ESPERA_S` com o mesmo padrão de 300 s (`ESPERA_PADRAO_S`), dispensa sob `FORGE_ENTRADA=push`, link ou hook ausente. O aviso, com o mesmo texto, sai só na causa `CAUSA_PRAZO` (OSError, ValueError ou TimeoutExpired); o rc diferente do hook vira `saiu <n>` e segue sem aviso, como antes; dispensada e pega, calados.
- Specs reapontadas em tests/mutantes/v048-semaforo-agentes.json (a guarda do pedido da vez no forge-testes, a do envio, a do teto e a do link) e tests/mutantes/v049-mutante-teto-sem-vez.json (o retorno do prazo vencido): só `arquivo` e `de` mudam, a guarda e a lista de testes ficam as mesmas; os testes de tests/test_semaforo_rodada.py seguem rodando o forge-testes de verdade, agora com o módulo real.
- Spec nova tests/mutantes/v049-esperar-a-vez-unica.json: um mutante por guarda mudada em bin/forge-testes (a chamada da função única e os dois ramos do `if` do aviso), cada um com teste de comportamento num repositório descartável com espião do módulo; a isenção da cópia apagada aponta as guardas que a cobrem no módulo. O teste que lê a fonte (uma só definição) é a medida do cartão, não prova de guarda.
- Carga do módulo pelo arquivo (`spec_from_file_location` com a pasta do script), igual ao apoio e ao forge-mutante, funciona sob `python -I`. Todas as árvores de brinquedo que copiam o forge-testes e o executam passaram a copiar o forge_semaforo.py (busca por `forge_apoio_testes.py` em tests/); o mapa de bin/forge_semaforo.py ganhou os módulos que agora o carregam, com a expectativa em tests/test_testes_tocados.py.
- tests.test_esperar_a_vez_unica rodado à mão no head: 4 testes OK. Mutação das três specs do diff verde no CI do mesmo sha (ordem do dono: vale como prova, sem rerrodar).
- Tamanho: cerca de 30 linhas de código em bin/, dentro do teto H1. Fragmento em changelog.d/ presente; CHANGELOG.md intocado. Commits em Conventional Commits, mensagens claras.
- CI do head b4344bc9 (run 50642211981): todos os checks concluídos verdes, inclusive suíte 10/10, instalação e mutação; pendente só `bateria (espera parecer)`, que espera os pareceres.
