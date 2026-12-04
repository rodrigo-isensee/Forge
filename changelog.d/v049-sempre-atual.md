### Corrigido
- tests/test_sempre_atual: as classes do oráculo rodadas em processo deixam de recusar quando o `claude` que roda a suíte (ou o `bwrap` no pid 1 do sandbox) está acima do teste (32 testes vermelhos com registro vazio), e os pids fictícios do /proc dublado não colidem mais com o pid pequeno do teste no namespace do sandbox (I-186).
