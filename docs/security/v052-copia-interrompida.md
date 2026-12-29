---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-copia-interrompida
commit: 2b655b2896cd7a2e562384510a68bd018bdc1ca3
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v052, cópia interrompida (PR 1921, E900.574)

**Veredito: aprovado, sem achados.** Nos casos ensaiados, a limpeza interrompida não apaga trabalho não enviado, e a cópia limpa e já enviada continua saindo.

- ci: 2b655b2896cd7a2e562384510a68bd018bdc1ca3 verde
- afrouxamento real: não. Toda sobra que saía sem conferir passa a ser conferida, e nenhuma trava sai (motivo na seção "Afrouxamento").

## Gatilhos
Gatilhos: nenhum da lista da `R-SEGURANCA`; review pedido no brief, por remover pasta fora do sandbox, ao lado do sandbox vivo.

## Achados

## Sondas

## Requisitos R1 a R5
Do modelo de ameaças da E900.553 (documento local). Linhas de `bin/forge-copia` no head revisado; testes de `tests/test_forge_copia_interrompida.py`.

| ID | Estado | Evidência | Teste |
|---|---|---|---|
| R1 | cumprido | A marca só é dada depois da reconferência: `:2331` no `remover`, `:1784` no `tirar_worktree`. `terminar_lixo` (`:2138`) só apaga o nome que acaba na marca; o resto volta ao nome antes de a lista de cópias ser montada (`:2459`) | t1, t2, t3, t4, t6 |
| R2 | cumprido | A marca é o fim do nome, e o primeiro nome no `.lixo` acaba sempre na época | t1, com a cópia `x-ok` |
| R3 | cumprido | `voltar` (`:2120`): nome, nome com a época, `fica-*`. Uma pasta com conteúdo no destino faz a troca de nome falhar; só uma pasta vazia seria substituída, sem perda | t5 (dois) e o da sobra que não volta a nome nenhum |
| R4 | cumprido | `marcar` (`:2131`) vem antes da remoção nos dois caminhos | t7 |
| R5 | cumprido | `:2149` testa o tipo sem seguir link; o que não é pasta só é listado. O link com a marca também não é seguido | t8 e o a9 de `tests/test_forge_copia_varrer.py` |

**Acréscimo do PR, fora de R1 a R5:** `mudou_no_lixo` (`:1744`) reconfere a worktree do `limpar` depois da troca de nome. Fecha a perda sem interrupção que o modelo deixava para outro cartão. O commit feito nesse instante não a segura, e isso não perde nada: o HEAD tem de seguir na branch, e a branch fica no principal.

## A sobra incompleta da versão antiga
**Não confunde a conferência a ponto de perder trabalho.** Ela volta uma vez ao nome e a conferência normal decide. Ensaiado com cópias fictícias, com a sobra sem a marca:

| O que falta na sobra | Resultado |
|---|---|
| Um ou todos os arquivos versionados, ou o índice (clone); os arquivos (worktree) | fica: "tem mudança ou arquivo novo" |
| O `.git` inteiro (clone ou worktree), ou tudo | fica: "não é uma cópia git" |
| HEAD, refs, objetos ou config do `.git` | fica: "outro repositório" |
| Só os registros de uso (`logs`) | sai: o resto está inteiro, limpo e na origem |
| Nada | sai, conferida |

Custo, já declarado no PR: a sobra incompleta ocupa o nome e é listada a cada passada até alguém tirá-la à mão. O motivo "outro repositório" pode confundir quem lê, mas a linha anterior da mesma passada diz que é remoção interrompida. A versão antiga só chegava à remoção depois da reconferência no `varrer`, e no `limpar` depois da conferência anterior à troca de nome.

## Outros ensaios
- **`git worktree prune` entre a interrupção e a passada seguinte** (o PR declarou não ensaiado): a administração sai, a worktree volta ao nome com o arquivo escrito e fica, porque a config não se lê.
- **`varrer` inteiro dentro da janela do `limpar`** (o `limpar` não pega a trava): com escrita, a worktree volta e o arquivo fica; sem escrita, o `varrer` a confere e apaga. Nos dois casos o `limpar` sai com rc 1, sem apagar nada.

## Afrouxamento
- A sobra sem a marca não passa mais pela conferência de processo em uso em `terminar_lixo`, porque ali ela só muda de nome. Para sair, passa por duas em `remover` (`:2306` e `:2324`).
- O que não é pasta e não tem a marca deixa de contar como falha: antes a remoção era tentada e falhava. É só o código de saída; nada passa a ser apagado.
- `commits=False` em `sujeira` só é usado na conferência nova. As antigas seguem iguais.
- Nos dois testes que já existiam mudou só o nome da sobra montada. Os dois mutantes antigos seguem a linha que mudou e provam a mesma guarda.

## Limites
- Testes rodados aqui: `tests/test_forge_copia_interrompida.py` e `tests/test_forge_copia_varrer.py`, 147 testes, OK. A suíte e a mutação são as do CI do head: verdes; só a bateria final espera os pareceres.
- `SIGKILL` e queda de energia não foram ensaiados.
- Uma cópia antiga do plugin que limpe a mesma pasta ainda apaga a sobra sem conferir, até ser atualizada.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do código, testes do repositório e sondas em pasta temporária; nenhuma limpeza rodou em cópia real. Varredura de segredos local não rodou; o diff não traz credencial, por leitura.
