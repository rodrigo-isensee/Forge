### Corrigido
- CI: a espera de parecer ou de rótulo aparece em andamento (status pending, amarelo) e não verde na lista do PR, por um workflow próprio (`espera.yml`, `workflow_run`) que é o único com `statuses: write`; o `ci.yml` e o `catraca.yml` seguem sem escrita, presos por teste; o check exigido segue ausente e barrando (PARECERES-ESPERA-AMARELA, v048 E14.620).
