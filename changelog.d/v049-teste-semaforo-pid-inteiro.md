### Corrigido
- Teste do semáforo do pre-push: o semáforo de mentira grava o pid inteiro (arquivo temporário e troca de nome) antes de poder ser encerrado, e pid ausente, vazio ou pela metade é falha; o teste não cai mais por ler o arquivo no meio da gravação (E1.3663)
