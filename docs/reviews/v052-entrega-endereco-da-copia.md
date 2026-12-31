---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-entrega-endereco-da-copia
commit: 4d0c371d517646cf3965ca1afdaa9e129348ac5f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, a entrega recusa a cópia com endereço de outro repositório (E900.1391, volta 1)

## Achados
- A4 (recomendado) bin/forge_pareceres.py:216 · segue aberto: `repositorio_do_remoto` e o `origin_do_forge` do bin/forge-check (linha 1632) repetem a conta que está em `repositorio_da_url`; as duas podem chamar a função. São linhas anteriores a este PR

## Parecer
**Aprovado.** Os três bloqueantes da rodada anterior fecharam, e o conserto do ambiente, pedido pela segurança, está certo no código e tem teste.

**Delta lido.** `forge-check parecer delta`, de 58d00d006c37 a 4d0c371d5176, e, do head reprovado 599948edf722 em diante, os três commits de conserto e os dois merges da develop. Os merges não têm resolução manual (`git show --remerge-diff` vazio nos dois). O que o delta traz do `bin/forge-check` veio da develop.

**Achados anteriores.**
- A1, fechou: o brief é selado antes da troca do `origin`, e o teste não lê mais a develop publicada. A suíte e a mutação da `v0481-d2-no-brief-2.json` passaram no CI, que tem rede.
- A2, fechou: `remoto_sem_manutencao(outra)` logo depois do clone.
- A3, fechou: o módulo declara no `COBRE` os dois manifestos do plugin.
- A4, recomendado, segue aberto e não bloqueia.

**Conserto do ambiente.** `endereco_com_o_ambiente` resolve o `origin` com as `GIT_CONFIG_*` de quem chama, sem a config do usuário e a do sistema, e exige o repositório do projeto. A recusa cobre `insteadOf` e `remote.origin.url`, por `GIT_CONFIG_COUNT` e por `GIT_CONFIG_PARAMETERS`; a troca de ssh por https do mesmo repositório passa. O `safe.directory=*` vale só nessa leitura, que não usa a rede. A mensagem não mostra o endereço lido e diz o que tirar.

**Leitura num lugar só.** No que o PR acrescenta, sim: a comparação está em `comparavel`, usada pelas duas leituras, e a coleta das variáveis em `config_do_ambiente`, usada também por `proxy_do_ambiente`, sem mudar o comportamento desta. O trecho que a spec `v052-leitura-com-proxy.json` procura voltou a existir uma vez só.

**Limite conhecido.** O corpo do PR o diz: endereço fora da forma host/dono/repositório, numa sessão que troca ssh por https pelo ambiente, é recusado, com o contorno escrito. Diz também que a cópia de projeto fora de `.forge/wt/` só tem a recusa da troca de endereços.

**Provas à mão.** Os cinco testes mudados na volta: `Ran 5 tests in 36.394s`, `OK`. Sonda só de leitura em cinco cópias legítimas (a principal e quatro de revisão), numa sessão com `GIT_CONFIG_COUNT` e `GIT_CONFIG_PARAMETERS` no ambiente: nenhum desvio, no modo Forge e no de projeto. Não rodei a suíte nem a mutação: valem as do CI.

afrouxamento real: não. A volta acrescenta uma recusa (o ambiente que leva a outro repositório), nenhuma recusa ou asserção existente sai, e a extração de `config_do_ambiente` mantém o mesmo filtro.

- ci: 4d0c371d517646cf3965ca1afdaa9e129348ac5f verde
