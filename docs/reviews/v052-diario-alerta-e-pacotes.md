---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-diario-alerta-e-pacotes
commit: 947cacb2e4b784fce0d540b320732673980ea08c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: aviso e pacotes do teste diário (PR 2006, E900.1110)

## Parecer
Aprovado, sem achados. O diff faz o que a etapa pede e nada além: duas linhas de comando em `.github/workflows/diario.yml`, teste, spec de mutantes e fragmento.

- **Busca do aviso** (`diario.yml:184`): considera só a issue aberta pelo próprio fluxo. No `gh` real, só leitura, o filtro devolve as três issues que o fluxo já abriu (uma aberta), então o próximo aviso continua na aberta. Sem nenhuma aberta, o passo segue criando: provado no teste com a de outro autor e com a do fluxo já fechada.
- **Pacotes** (`diario.yml:42`): os argumentos do `apt-get update` são iguais aos de `ci.yml:112` e `release.yml:71`, que usam a mesma imagem. Falha nas fontes do Ubuntu continua reprovando o passo.
- **Testes:** tiram o `run` de cada passo do próprio arquivo do fluxo e o executam com comandos falsos, em ambiente limpo. O `gh` falso compara o autor pelo nome exato. No head, 6 de 6 passam; com o fluxo da develop de hoje (`5aaf8f115f4a89cade139088033f58fe03ecf8c1`), 4 falham, pelo comportamento esperado, e 2 passam, porque guardam o que não muda.
- **Mutantes:** quatro declarados em `tests/mutantes/v052-diario-alerta-e-pacotes.json`, cobrindo as duas linhas mudadas; o job de mutação da spec passou no CI do head. Não rodei a mutação à mão.
- **Permissões, gatilhos e ações externas:** sem mudança.
- **Develop de hoje:** a junção simulada não tem conflito e o patch fica idêntico (mesmo `git patch-id`).

afrouxamento real: não. A busca ficou mais estrita, a criação do aviso sem issue aberta continua, e a instalação ainda reprova por falha nas fontes do Ubuntu ou por pacote ausente. Nenhuma regra, asserção ou guarda saiu.

Não verificado: o fluxo não foi disparado; a mudança só vale na rodada agendada depois de chegar à branch padrão.

- ci: 947cacb2e4b784fce0d540b320732673980ea08c verde

Lido no `gh pr checks 2006`: tudo concluído e verde, instalação inclusa; pendente só `bateria (espera parecer)`.
