---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 389e4629c66be680300a9c82d55cd2dd21756cea
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, cópia terminada só com os registros do Forge (PR 1824, E1.4048, volta por delta)

**Aprovado, sem achado aberto.** Os dois achados da rodada anterior estão corrigidos: repeti S7, S8 e S9 com sonda minha e a cópia e o commit ficam em todos os casos.

- ci: 389e4629c66be680300a9c82d55cd2dd21756cea verde

No run desse sha, as dez partes da suíte e a mutação das quatro specs estão verdes. Só `bateria (pareceres)` e `bateria` falharam, porque os pareceres ainda eram do head anterior.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção fora do sandbox.

## Delta lido e achados anteriores
Delta de 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff ao Revisar-sha: no domínio, só `bin/forge-copia`.

- **A3 (clone com worktree ligada que o git não lista): corrigido.** A pasta `worktrees` do git do clone não vazia, link ou que não abre segura o clone (`bin/forge-copia:1278`), sem depender do `worktree list`.
- **A4 (administração da worktree sem leitura): corrigido.** A varredura começa também pela pasta do git da cópia (`bin/forge-copia:1198`) e aplica ali a regra do arquivo sem leitura (`bin/forge-copia:1200`).

## Sondas repetidas
O mesmo cenário em três programas: a base fdbe6ab3d9871bf83f3e498c3e7ba7e771e1e1bf, a volta anterior e o Revisar-sha. O `varrer --apagar` rodou duas vezes seguidas em cada caso.

| Sonda | Base | Volta anterior | Revisar-sha |
|---|---|---|---|
| S7: `git worktree move` sem espaço para gravar; `limpar` e `varrer --apagar` | fica | sai, commit perdido | fica, commit legível na ligada |
| S8: `gitdir` vazio e ausente; `limpar` e `varrer --apagar` | fica | sai, commit perdido | fica, commit legível na ligada |
| S9: `logs/HEAD`, `logs`, `refs/bisect` e a ref dentro dela sem leitura; `varrer --enviadas --apagar` | fica | sai nos quatro | fica nos quatro |
| Controle da S9: tudo legível | fica | fica | fica, pelo commit fora dos ramos vivos |

No Revisar-sha, o motivo na tela é o da guarda nova em cada caso, e não outro que segurasse por acaso.

## Leitura do delta
- **Git da sombra:** o `varrer --apagar` confere a cópia por um git com pasta comum própria, mas a pasta do git que a varredura percorre continua sendo a real, do clone ou da administração da worktree. As duas guardas valem ali, por leitura.
- **Cópia limpa:** clone sem `worktrees`, com ela vazia ou com a ligada já removida, e worktree limpa, seguem saindo, pelos testes do PR.
- **Texto na tela:** os caminhos novos saem escapados, como os anteriores.

## Riscos aceitos e ferramentas
- **Aceito pelo dono (2026-12-26 12:53):** a perda do conteúdo dos seis registros.
- **Condição de instalação, não deste merge:** o A12 do modelo de ameaças.
- **Não sondado:** o `--entregues` com a administração sem leitura; por leitura, ele passa pela mesma `sujeira()`. Seguem sem sonda o erro de disco no meio da listagem e o sistema de arquivos que não informa o tipo da entrada.
- **Ferramentas:** leitura do delta, os 11 testes das classes `WorktreeLigadaCalada` e `GitAninhado` (verdes) e sondas em repositórios temporários, sem o privilégio que ignora a permissão. Mutação só pelo CI. Nenhuma varredura de dependência ou segredo: o delta não traz nenhum dos dois.
