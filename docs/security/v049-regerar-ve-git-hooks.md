---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-regerar-ve-git-hooks
commit: 7409645ae384503351df8507bc27f327135d1c54
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049 (PR 1680, `--regerar` vê os hooks e o config do git)

- ci: 7409645ae384503351df8507bc27f327135d1c54 verde

Etapa E1.3450. Lido: `4a1ecb57..7409645a`, em `bin/forge-testes`, nos testes, nas duas specs de mutação e no fragmento.

**Afrouxamento real: não.** Nada foi removido nem dispensado. A comparação antiga continua inteira e ganhou dois caminhos; toda mudança de resultado é de saída 0 para saída 2.

## Gatilhos
Gatilhos: controles do Forge (guarda de escrita do envio, em `bin/`, nos `SENSIVEIS` de `tests/catraca.py`).

## Achados
- A1 (recomendado) bin/forge-testes:1426 · não explorável: `lexists` trata permissão negada como ausência. Com `hooks/` em 0644 (lista, não entra), o hook alterado sai 0 sem aviso (reproduzido), contra o "ilegível, OSError" da docstring. Usar `lstat` e ignorar só o arquivo inexistente.
- A2 (recomendado) bin/forge-testes:1423 · não explorável: `config.worktree` fica fora. Com `extensions.worktreeConfig` já ligada, o gerador muda ali o `core.hooksPath` efetivo e sai 0 (reproduzido); desligada, o git ignora o arquivo. Somar o do diretório comum e o da worktree.
- A3 (recomendado) bin/forge-testes:1475 · não explorável: o nome do arquivo sai cru no stderr. Quebra de linha e ESC no nome forjam a linha `regerar rc=0` (reproduzido); a saída segue 2. Imprimir o caminho sem caractere de controle.

## Sondas

## Ataques do brief
Sondas locais, em repositório temporário. As de permissão rodaram sem o privilégio que ignora o modo do arquivo.

| Ataque | Resultado |
|---|---|
| Link em `hooks`: destino trocado, `hooks` ou `config` virando link | sai 2 com o caminho |
| Conteúdo alterado do outro lado de um link que já existia | sai 0, por desenho (`test_link_nos_hooks_do_git_nao_e_seguido`) |
| FIFO já no lugar, criado ou no lugar de um hook | não trava; o criado e o trocado saem 2 |
| Hook que muda e volta antes da segunda leitura | sai 0 |
| Escrita por processo solto, depois da segunda leitura | sai 0, e o hook fica gravado |
| Hook ilegível, antes ou por ação do gerador | sai 2, sem veredito |
| `hooks/` ilegível (0000) | sai 2, sem veredito |
| `hooks/` em 0644, aberta e refechada pelo gerador | sai 0 em silêncio (A1) |
| Caractere de controle no nome | sai 2, mensagem forjável (A3) |
| Nome que não é UTF-8 | sai 2, nome escapado |
| `config.worktree` com a extensão desligada e ligada | sai 0 nas duas (A2) |
| `info/attributes` | sai 0 |

## `config.worktree` e `info/attributes`
**Não são furo explorável agora.** O gerador é código do próprio autor e já roda com a conta dele: pode escrever fora do repositório ou depois da segunda leitura. A guarda pega o gerador com defeito, não contém um hostil.

- `config.worktree`: só vale com `extensions.worktreeConfig` ligada, o que não ocorre no repositório da fábrica. Ligá-la durante o gerador muda o `config` e sai 2. Fica recomendado (A2).
- `info/attributes`: só associa arquivo a um filtro que já exista em alguma configuração do git; criá-lo no `config` do repositório sai 2. Sem achado.

## Detalhe dos achados
Os três têm severidade baixa, esforço P e dono `tech-lead` (autor); viram cartão.

- **A1:** exige `hooks/` já sem permissão de entrada. Nesse modo o git de um usuário comum também não executa o hook, então o silêncio não dá execução.
- **A2:** exige a extensão ligada antes, por outra pessoa ou ferramenta.
- **A3:** engana só quem lê o texto; não achei em `bin/`, `hooks/`, `scripts/`, `.githooks/` nem `.github/` quem decida por essa linha.

Limite que não pede correção: comparar duas fotografias não vê o que muda e volta, nem o que é escrito depois.

Fora do delta (cartão, sem achado): gerador que marca `tests/config.json` como `assume-unchanged` e o altera sai 0 (reproduzido). O `git status` deixa de mostrar o arquivo, e essa leitura não mudou neste PR.

## Provas
- CI no head: execução 51367968438 concluída com sucesso, com a suíte em 10 partes, a instalação e a mutação das duas specs verdes. Pendente só o check que espera os pareceres.
- Local: classe `Regerar`, 22 testes, OK. Suíte e mutação não rodaram aqui.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Revisão por leitura e sondas locais; nenhuma varredura automática foi rodada, porque o diff não traz dependência, segredo nem workflow.
