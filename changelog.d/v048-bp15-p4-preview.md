### Adicionado
- modelo de CI do projeto: preview por PR como artefato no job suíte, desligado por padrão; liga com a variável PREVIEW_PASTA, só em PR do próprio repositório (nunca de fork), com teto PREVIEW_LIMITE_MB (padrão 100, por env) e retenção de 2 dias; sem segredo no job e sem pull_request_target; skill ci-cd com saldo zero de caracteres; testes e 7 mutantes (v048 E14.1160, BP15 P4).
