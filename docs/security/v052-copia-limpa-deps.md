---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-limpa-deps
commit: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.2090 (PR 2132, volta 1)

Aprovado, com três recomendações não exploráveis. O registro fecha o A1: nas sondas, nenhuma cópia com a pasta do modelo saiu sem a tentativa de gravar a linha ter dado certo, e a gravação recusada sempre devolveu a cópia inteira ao nome.

Gatilhos: nenhum da lista; classe C (guarda da limpeza de cópias).

- ci: fd44c9ad81b2610a99c493a3c7a25e31eb0917fa verde

afrouxamento real: sim. O PR segue soltando a cópia que antes ficava, pela decisão D1 do dono (2026-12-14 14:14); o delta desta volta não afrouxa nada, só acrescenta um motivo para a cópia ficar.

## Achados
- A2 (recomendado) bin/forge-copia:1917 · não explorável: segue aberto, o delta não toca nele. Um volume montado dentro de uma subpasta de cache passa por conteúdo do cache, e a remoção desceria nele; montar ali pede privilégio de administrador. Correção: segurar a pasta de outro dispositivo.
- A3 (recomendado) bin/forge-copia:2341 · não explorável: disco cheio no meio da gravação deixa meia linha sem quebra no fim; a cópia fica, mas a linha da próxima cópia apagada cola nela e o JSON das duas não se lê. Correção: começar por quebra de linha se o último byte do arquivo não for uma.
- A4 (recomendado) bin/forge-copia:2339 · não explorável: registro trocado por FIFO pendura a limpeza com a cópia no .lixo, e por ligação dura a linha vai para o outro arquivo; a pasta de estado fica fora da escrita do sandbox. Correção: abrir com O_NONBLOCK e exigir arquivo regular com uma ligação só.

## Sondas

## Delta lido
`93c4e512f0cc7a05465134c7636498f63bec23ef..fd44c9ad81b2610a99c493a3c7a25e31eb0917fa`: `bin/forge-copia` (27 linhas), o fragmento do changelog, o teste e a spec nova de mutantes. A linha sai depois da última conferência e antes da remoção, nos dois caminhos que apagam cópia (`bin/forge-copia:2263` no `limpar`, `bin/forge-copia:2857` no `varrer`). A sobra que uma varredura posterior termina já passou por ela.

## Ataques ao registro
Em pasta temporária, com projeto, origin e `gh` de mentira:

| Ataque | Modos | Resultado |
|---|---|---|
| registro trocado por link, com alvo e sem alvo | `limpar` e `varrer` | cópia fica; alvo intacto, e o ausente não é criado |
| registro trocado por ligação dura | `limpar` e `varrer` | cópia sai, e a linha é acrescentada no outro arquivo (A4) |
| registro trocado por FIFO | `limpar` e `varrer` | pendura (parei em 25 s), nada apagado; morto o `limpar` e tirado o FIFO, o `varrer` devolveu a cópia ao nome, conferiu e gravou a linha (A4) |
| pasta de estado trocada por link | `limpar` e `varrer` | cópia sai, com a linha gravada no alvo do link; quem troca essa pasta já escreve nela |
| sem permissão (erro injetado: a sonda roda como administrador) | `varrer` | cópia fica |
| sem espaço (teto de tamanho de arquivo, com 50 bytes gravados) | `limpar` e `varrer` | cópia fica; meia linha sobra no registro (A3) |
| 8 nomes com caracteres de 4 bytes, quebra de linha e sequência de terminal | `limpar` | uma linha só, de 11.092 bytes, com a contagem certa |
| 20.000 arquivos no cache | `limpar` | uma linha de 432 bytes, com a contagem certa |
| escrita no cache antes da releitura no `.lixo` | `varrer` | cópia sai, e a linha conta o arquivo e diz o nome |
| escrita fora do cache antes da releitura no `.lixo` | `varrer` | cópia fica, sem linha |
| escrita entre a gravação e a remoção, no cache e fora dele | `varrer` | o arquivo sai com a cópia, e a linha diz zero |
| cópia indicada por caminho com link | `limpar` | cópia sai, com a linha |

A escrita entre a gravação e a remoção cai na janela que a rodada 1 já registrou e que existe na base para qualquer arquivo. O delta a alonga só pelo tempo de gravar uma linha. A consequência para a D1: o registro não mostra a perda dessa janela.

## Detalhe dos achados
- **A1 fechado:** a linha `dependencias` traz caminho, head, chave da âncora, contagem e até 5 nomes, em todo modo que apaga (`bin/forge-copia:2347`). Prova: classe `Registra` de `tests/test_copia_limpa_deps.py`, 9 testes verdes na cópia de revisão.
- **A2**, severidade baixa, esforço P, dono `tech-lead`: sem mudança.
- **A3**, severidade informativa, esforço P, dono `tech-lead`. Sem atacante: pede disco cheio naquele instante. Perde-se a leitura automática de uma linha, e o texto dela continua no arquivo.
- **A4**, severidade informativa, esforço P, dono `tech-lead`. Quem troca o registro já escreve fora do sandbox com a conta do dono, e não ganha nada novo com isso. A abertura já era assim nos modos `--enviadas` e `--entregues`; o delta a leva ao `limpar` e ao `varrer` simples.

## Riscos aceitos e ferramentas
Perda aceita pelo dono na D1, sem risco novo a aceitar. Ferramentas: leitura do diff, sondas próprias e a classe nova de testes. Suíte e mutação só no CI: li no registro do job os 12 mutantes de `tests/mutantes/v052-copia-limpa-deps-3.json`, todos mortos; das outras duas specs, vale a conclusão verde dos jobs.

## Rodada 1 (E900.2072), texto sem mudança
Só os títulos desceram um nível. Os achados daqui valem com o estado dado acima.

### Resumo da rodada 1

Aprovado, com duas recomendações não exploráveis. Nas sondas, a limpeza só apagou o que a decisão D1 aceita perder; todo outro trabalho escondido ou trocado antes da última conferência segurou a cópia.

Gatilhos: nenhum da lista; classe C (guarda da limpeza de cópias).

- ci: 93c4e512f0cc7a05465134c7636498f63bec23ef verde

afrouxamento real: sim. A pasta de dependências ignorada segurava sempre a cópia e agora pode sair com ela; a decisão D1 do dono (2026-12-14 14:14) autoriza, e o título do PR diz a perda.

### Achados da rodada 1
- A1 (recomendado) bin/forge-copia:2322 · não explorável: a D1 reabre se o limpeza.jsonl mostrar perda fora da âncora, mas a linha dele não diz se a cópia tinha dependências nem o que havia nos caches, e o limpar e o varrer --apagar simples não gravam linha. Correção: registrar isso, ou o dono trocar a condição.
- A2 (recomendado) bin/forge-copia:1909 · não explorável: um volume montado dentro de uma subpasta de cache passa por conteúdo do cache, e a remoção desceria nele. Visto na leitura, não reproduzido; montar ali pede privilégio de administrador. Correção: segurar a pasta de outro dispositivo.

### A perda cabe na D1?
Sim. O que saiu nas sondas, até a última conferência, foi só isto:
- arquivo dentro de uma subpasta de um dos dois caches, inclusive um repositório nu (sem a pasta `.git`) posto ali;
- arquivo do modelo editado com o mesmo tamanho e com o mtime reposto.

O arquivo de fora com ligação dura para dentro do cache continuou intacto. A única borda que o texto da D1 não cita é o volume montado do A2, cujo conteúdo mora fora da cópia.

### Ataques feitos
Em pasta temporária vazia, com projeto, origin e `gh` de mentira:
- **Marca e âncora:** chave sem âncora, com uma âncora falsa posta dentro da cópia, e marca que é FIFO: seguram. A chave só é aceita com 64 hexadecimais, e a âncora sai da pasta de estado, fora da cópia (`fora_da_ancora`, `bin/forge-copia:1880`).
- **Troca durante a limpeza:** 30 combinações no `limpar`, em 5 momentos: arquivo a mais, arquivo editado, e a pasta de dependências, a subpasta que a contém e a própria cópia trocadas por link ou por outra pasta. Todas ficaram, e o alvo dos links ficou intacto. No `varrer --apagar`, o arquivo posto em 3 momentos antes da última conferência também segurou.
- **Depois da última conferência:** o arquivo escrito já dentro do `.lixo` sai com a cópia (2 sondas no `varrer --apagar`). Essa janela já existia na base para qualquer arquivo, e este PR não mexe nela.
- **Nomes e tipos:** nome que não é UTF-8, com quebra de linha e com sequência de terminal, FIFO (também no cache), modo de pasta mudado, `.git` em arquivo no cache e arquivo posto no índice: seguram, e o motivo sai escapado.
- **Link em cada nível, duas pastas de dependências, pasta aninhada e âncora ilegível:** cobertos por `tests/test_copia_limpa_deps.py`, 18 testes verdes na cópia de revisão.

### Detalhe dos achados da rodada 1
- **A1**, severidade informativa, esforço P, dono `tech-lead`. Não há caminho de ataque: a conferência impede a perda fora da âncora. O que falta é o sinal que a própria D1 escolheu para reabrir a decisão (`registrar`, que o `remover` só chama nos modos `--enviadas` e `--entregues`).
- **A2**, severidade baixa, esforço P, dono `tech-lead`. Quem monta o volume é o administrador da máquina, e não vi fluxo do Forge que monte algo na cópia. O ambiente negou a montagem, por isso não há sonda.

### Riscos aceitos e ferramentas da rodada 1
Perda aceita pelo dono na D1, sem risco novo a aceitar. Ferramentas: leitura do diff, sondas próprias e o teste novo. Suíte e mutação (31 mutantes, duas specs) só no CI, verdes no commit revisado. Não li o texto do registro dos mutantes, que fica num endereço fora da rede liberada; vale a conclusão dos dois jobs.
