---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 0c32f373dd56b14906a4a15f9e37f125ec188e93
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, cópia terminada só com os registros do Forge (PR 1824, E1.4029, volta por delta)

**Reprovado por um achado novo da mesma família.** O A1 anterior está corrigido: S1, S2 e S3 agora seguram a cópia. Mas ainda há leitura que falha sem texto na saída de erro: um repositório aninhado com o `.git` ilegível some do status em silêncio, e a cópia sai.

- ci: 0c32f373dd56b14906a4a15f9e37f125ec188e93 verde

Checks do head verdes, com a mutação das duas specs do diff; pendente só o que espera o parecer.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção fora do sandbox.

## Achados
- A2 (bloqueante) bin/forge-copia:1209 · Repositório aninhado só com o `.git`, e ele (ou HEAD, ou objects) ilegível: status com rc 0, nada na lista e nada no erro padrão. A base segurava pelos registros; agora a cópia sai e a 2ª rodada apaga os commits dali. Reproduzido (S4 a S6).

## Sondas
- S4 · seis registros e `dados/` ignorada, repositório com um commit e sem arquivo na árvore, `dados/.git` com modo 000; `varrer --seco` · espera: fica, como na base · obtido: sairia
- S5 · a mesma cópia; `varrer --apagar`, `dados/.git` volta a 755, `varrer --apagar` · espera: a cópia e o commit ficam, como na base · obtido: 1ª rodada a move ao .lixo e falha; a 2ª apaga tudo
- S6 · o mesmo com modo 000 só em `dados/.git/HEAD`, só em `dados/.git/objects`, e com `dados/` não ignorada · espera: fica, como na base · obtido: sairia nas três

## Delta lido e achado anterior
Delta de 676dc7ceaf4ffc8f91a21040f44ade49260b9919 ao head, pelo `forge-check parecer delta`: só `bin/forge-copia` no domínio.

- **A1 anterior (pasta ilegível ao lado dos registros): corrigido.** Repeti S1, S2 e S3 com sonda minha, no `limpar`, no `varrer --seco` e no `varrer --apagar` em duas rodadas: a cópia e o trabalho ficam nas três pastas.
- **`.forge/run` ilegível:** segura só a cópia dela, pelo teste do PR, que rodei verde.

## Respostas ao brief
**Ainda há leitura que falha sem aviso e solta a cópia?** Sim, a do A2. As outras que sondei seguram:

| Leitura negada | Resultado no head |
|---|---|
| Pasta que lista os nomes, mas não abre a subpasta (modo 444) | segura, pelo aviso |
| Pasta de bytecode com modo 000 | segura, pelo aviso |
| Arquivo versionado, mudado e com modo 000 | segura, pela mudança |
| Ref do stash ilegível, com e sem o log dela | o `stash list` cala com rc 0, mas o `rev-list` falha e segura |
| Ref de outra branch com commit local, com o log ou a pasta de logs ilegível | segura: o `rev-list` falha |
| Repositório aninhado legível, ou com `.git` ilegível e arquivo na árvore | segura, pela lista do status |
| Repositório aninhado só com o `.git`, ilegível | **solta: achado A2** |

**O texto do git vai à tela sem caractere de controle?** Sim. Com uma pasta ilegível cujo nome tem escape de terminal, campainha, quebra de linha, controle de 8 bits e inversão de texto, nenhum saiu cru, no `varrer` e no `limpar`. O código imprime só a primeira linha e a escapa.

## Detalhe dos achados
**A2: o repositório aninhado que não se lê some do status.** Severidade baixa a média; esforço P; dono: o autor do corte 1 (E1.4020).

- **Evidência:** a `sujeira()` só segura se o status escreve na saída de erro (`bin/forge-copia:1209`). Sem conseguir ler o `.git` aninhado, o git deixa de tratar a pasta como repositório e pula o `.git` sem avisar.
- **Caminho:** um contêiner com outro usuário, ou um agente com erro, deixa numa subpasta da cópia um repositório cujo `.git` o dono da limpeza não lê, com commits e a árvore vazia (clone sem checkout, por exemplo). O item acaba, a limpeza roda e, quando a permissão volta, os commits somem.
- **Limite:** é mais estreito que o A1. Um só arquivo na árvore do repositório aninhado já segura a cópia.
- **Por que bloqueia:** a perda está reproduzida, a base segurava essa cópia e a decisão do dono só cobre aquela em que "só restam" os registros. Sem registros o head também solta; nesse caso a comparação com a base não foi conclusiva.
- **Correção mínima:** segurar a cópia com qualquer entrada `.git` abaixo da raiz (pasta, arquivo ou link), achada por uma varredura própria da árvore que também segura quando uma pasta não abre. Não depende do aviso do git. O repositório aninhado legível já segura hoje, então a regra não deve prender cópia legítima nova. É proposta, não testei: o autor mede o tempo numa árvore grande.
- **Teste e mutante:** S4 a S6 no `limpar` e no `varrer --apagar`, e um mutante que desliga a varredura.

## Riscos aceitos e ferramentas
- **Aceito pelo dono (2026-12-26 12:53):** a perda do conteúdo dos seis registros.
- **Condição de instalação, não deste merge:** o A12 do modelo de ameaças.
- **Não sondado:** erro de disco no meio da listagem de uma pasta e sistema de arquivos que não informa o tipo da entrada.
- **Ferramentas:** leitura do delta, os 11 testes do arquivo do PR (verdes) e sondas em repositórios temporários, sem o privilégio que ignora a permissão. Mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o delta não traz nenhum dos dois.
