### Corrigido
- forge-check brief gerar --volta parte do último brief selado da branch: o brief nunca selado (sem a linha brief selado com o sha256 dele no Histórico do pedido) não conta como volta, não é sucessor do anterior e não serve de anterior, na geração e na conferência; o selado segue contando para a R-QA, também se editado depois do selo (v048 E14.374, E14.385)
