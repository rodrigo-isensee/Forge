---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: ec5c5d51b5cbf03146f663206513b5722502d340
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052-copia-criada-por-link (PR 1992, E900.1011)

Gatilhos: controle do Forge (`hooks/agentes.py`)

- ci: ec5c5d51b5cbf03146f663206513b5722502d340 verde

afrouxamento real: não. A conferência nova só roda depois que as três anteriores (link, repositório próprio, branch) já aceitaram a cópia, e só pode trocar o aceite por recusa. Nenhuma asserção de teste existente mudou.

## Achados
- A1 (recomendado) hooks/agentes.py:1027 · erro ao examinar a pasta de objetos (conteúdo malformado ou leitura que falha) sobe até `recusa_da_copia`, que registra e libera. Só o texto fora do UTF-8 recusa. Tratar em `objetos_de_fora` erro de leitura, de valor e de recursão como recusa, com teste.
- A2 (recomendado) hooks/agentes.py:1015 · não explorável: a cópia que busca objetos sob demanda noutra pasta local não é vista. A ferramenta de cópias não cria essa forma, e quem a cria já escreve na cópia. Dizer o limite na docstring ou recusar quando a origem da busca for pasta local.

## Sondas

## Respostas do brief
- **Outra forma de usar objetos de fora:** nas formas comuns, não. As que passam são o erro de leitura (A1) e a busca sob demanda (A2).
- **O erro de leitura segura o PR?** Não. Severidade baixa: a regra de liberar com registro já existia, antes do PR toda cópia dessas passava, e a conferência é do momento do disparo: quem escreve na cópia pode mudá-la depois. É proteção contra engano, não barreira contra quem controla a cópia. Por ser recomendação sem a marca de não explorável, A1 volta ao autor antes do merge (`R-SEGURANCA`).

## Detalhe dos achados
- A1: baixa, esforço P, dono `tech-lead`. Reproduzido no hook inteiro, no disparo (duas causas) e na retomada (uma). O exame acontece em `tem_link` (:1010) e na leitura e resolução das linhas (:1027 a :1037); a guarda precisa cobrir os dois trechos. A pasta que some durante a leitura segue sem recusar, como hoje.
- A2: informativa, esforço P, dono `tech-lead`. Reproduzido no hook inteiro.

## Classe percorrida
Hook inteiro, em repositório descartável, salvo onde diz leitura.

| Forma | Resultado |
|---|---|
| `info/alternates` para outra cópia: absoluto, relativo, entre aspas, com fim de linha CRLF | recusa |
| `commondir` para outra cópia ou para o repositório da sessão | recusa, pelo `repositorio_proprio` |
| `.git` arquivo para pasta de fora ou para outra cópia; worktree de outra cópia | recusa, pelo `repositorio_proprio` |
| pasta das bases, ou `objects` da base, por link | recusa |
| `alternates` encadeado dentro da base da ferramenta | aceita; o sandbox não deixa o agente escrever na pasta das bases (conferido), e o `forge-copia` recusa essa base ao criar a cópia (`bin/forge-copia:2877`, leitura) |
| `http-alternates` | aceita, e o git local não leu objetos por ele |
| variável de ambiente que aponta objetos | não é da cópia; o `git()` do hook descarta as `GIT_*` herdadas (leitura) |
| pasta montada | não sondada; por leitura, a conferência não a distingue de pasta comum |
| clone comum e clone local com arquivos compartilhados por hardlink | aceita, como deve |

## Provas e ferramentas
- CI do head: suíte em 10 partes, mutação das duas specs, instalação e catraca verdes; pendente só `bateria (espera parecer)`.
- Rodado aqui: `tests.test_agentes_copia_por_link` (16 testes, OK) e as sondas da tabela.
- Falso positivo: `objetos_de_fora` sobre as 356 cópias reais da máquina, só leitura: nenhuma recusada, no máximo 3 ms cada.
- Riscos aceitos: nenhum. Ferramenta que faltou: `gitleaks`; o diff do hook, do teste e do changelog foi lido inteiro, sem segredo.
