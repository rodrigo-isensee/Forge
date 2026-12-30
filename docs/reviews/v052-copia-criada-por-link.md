---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-criada-por-link
commit: ec5c5d51b5cbf03146f663206513b5722502d340
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, cópia com objetos de outra pasta (PR 1992, E900.1009)

## Parecer
Aprovado, sem achados. O diff faz o que o conserto pede: a cópia já criada que lê objetos do git de outra pasta é recusada no disparo e na retomada, e nada além disso muda no hook.

afrouxamento real: não. A conferência nova só roda depois que a cópia passou em todas as anteriores (não é link, é do repositório, está na branch) e só acrescenta uma recusa; nenhum caso antes recusado passa a ser aceito.

- ci: ec5c5d51b5cbf03146f663206513b5722502d340 verde

## O que foi conferido
- **O que ela percorre** (`hooks/agentes.py`, `objetos_de_fora` e `tem_link`): `.git/objects` como link, link em qualquer nível dentro dela e cada linha de `info/alternates`, pelo caminho real. Só vale a base de objetos da ferramenta, na mesma pasta de estado e com a mesma forma de nome que o `bin/forge-copia` usa. A worktree fica de fora porque o `repositorio_proprio` já conferiu o repositório dela.
- **Custo:** a leitura para no primeiro link. Nas 356 cópias existentes na máquina, a mais lenta levou 0,022 s; numa pasta de teste com 51.200 arquivos soltos, 0,013 s. O prazo do hook é de 10 s.
- **Quando não consegue ler:** a pasta que some durante a leitura não conta como link; o `alternates` ausente é cópia própria; o que não é UTF-8, passa do limite ou é um FIFO recusa. Outro erro de leitura (permissão, ou `alternates` como pasta) segue a regra que o hook já tinha: registra e libera. O PR declara esse limite, e antes dele esses casos também passavam.
- **Mensagem:** diz a causa (usa objetos de outra pasta) e o comando (`forge-copia clone`), distinta da mensagem de cópia sumida; o teste confere que ela sai inteira.
- **Cópias de hoje:** a função foi executada, só em leitura, nas 356 cópias: 354 clones (341 com a base da ferramenta) e 2 worktrees, nenhuma recusada e nenhum erro.
- **Testes:** `tests.test_agentes_copia_por_link`, 16 testes, OK. A mutação das duas specs do diff passou no CI. O módulo `tests.test_hooks` rodou no CI: a anotação de tempos da parte 1 registra 184,3 s dele, e as 10 partes estão verdes.
- **Integração:** `git merge-tree` com a develop em d46c45daec07da909b47ef1f24f0229377bbc6d6 sai 0, sem conflito.

Check pendente no head: só `bateria (espera parecer)`, que espera este parecer.
