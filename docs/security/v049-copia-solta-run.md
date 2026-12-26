---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-solta-run
commit: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049, cópia terminada só com os registros do Forge (PR 1824, E1.4041, volta por delta)

**Reprovado por um caso novo da mesma família.** O A2 anterior está corrigido: S4, S5 e S6 agora seguram a cópia. Na busca pelas outras leituras caladas, achei duas que ainda soltam: o registro de worktree ligada com o `gitdir` vazio (A3, apaga commits) e a pasta de administração da worktree sem leitura (A4, tira o último nome do commit).

- ci: 8451a40f4e02bccdaf5bbfb0c030c13d8452cbff verde

Mutação das três specs verde no CI; pendente só `bateria (espera parecer)`.

## Gatilhos
Gatilhos: nenhum item da lista da R-SEGURANCA; parecer pedido pelo brief, por afrouxar a guarda COPIA-LIMPAR-PYCACHE de uma remoção fora do sandbox.

## Achados
- A3 (bloqueante) bin/forge-copia:1242 · explorável: S7 · Clone com worktree ligada cujo `gitdir` está vazio ou ausente: `worktree list` e `rev-list` a pulam com rc 0. A base segurava pelos registros; agora a cópia sai e os commits que só a ligada tem são apagados. Reproduzido (S7, S8).
- A4 (recomendado) bin/forge-copia:1272 · A varredura não olha a administração da worktree, que fica no principal. Com `logs` ou `refs/bisect` dela sem leitura, o `--enviadas` a solta, embora a segure quando lê. O objeto fica no principal, sem ref nem reflog. Reproduzido (S9).

## Sondas
- S7 · clone com os seis registros e worktree ligada em --detach com um commit; `git worktree move` sem espaço para gravar deixa `worktrees/<id>/gitdir` com 0 byte; `varrer --apagar` · espera: fica · obtido: apagada, e a ligada deixa de abrir
- S8 · o mesmo clone com `gitdir` vazio e com `gitdir` ausente; `limpar` pela base e pelo head · espera: fica, como na base · obtido: base rc 2 e fica; head rc 0 e apaga nos dois casos
- S9 · worktree com registro, commit feito em --detach e volta à branch, `logs/HEAD` da administração em modo 000; `varrer --enviadas --apagar` · espera: fica, como com o log legível · obtido: apagada; nenhuma ref nem reflog alcança o commit

## Delta lido e achado anterior
Delta de 0c32f373dd56b14906a4a15f9e37f125ec188e93 ao head, pelo `forge-check parecer delta`: só `bin/forge-copia` no domínio.

- **A2 anterior (repositório aninhado ilegível): corrigido.** S4 e S6 ficam nas seis combinações (`.git`, `HEAD` ou `objects` fechado, pasta ignorada ou não). Na S5, a cópia e o commit sobrevivem às duas rodadas do `varrer --apagar`.
- **`.git` como arquivo e como link:** os cinco casos ficam: arquivo legível, arquivo sem leitura, link bom, link sem alvo e link para pasta fechada.

## Busca pela família inteira
Li a `sujeira()`, a `conferida()`, a `enviada()`, o `uso_recente()` e o caminho até apagar no `limpar` e no `varrer`, e sondei o que podia calar:

| Leitura que falha ou vem incompleta | Resultado no head |
|---|---|
| Ref de branch vazia, com e sem reflog | segura |
| Ref do stash vazia | segura, pelo `rev-list` |
| Worktree ligada com `gitdir` vazio ou ausente | **solta: A3** |
| Administração da worktree: `logs`, `logs/HEAD`, `refs/bisect` ou a ref dentro dela sem leitura, no `--enviadas` | **solta: A4** |
| `.git/logs` trocado por link para pasta de fora, com o reflog fechado | solta; não vira achado, porque o git não cria esse link e não achei causa realista |

Por leitura, sem sonda: `gh`, `ls-remote`, `ls-files`, `rev-parse` e a config que falham seguram a cópia. O `--entregues` usa a mesma `enviada()`, então o A4 deve valer nele.

## Detalhe dos achados
**A3: a worktree ligada que o git não lista.** Severidade média; esforço P; dono: o autor do corte 1 (E1.4032).

- **Caminho:** o disco enche durante um `git worktree move`. O git falha, mas já moveu a pasta e zerou o `gitdir`. A ligada segue abrindo e aceitando commits, e o clone deixa de listá-la. O item acaba, a limpeza apaga o clone e os commits da ligada vão junto. Disco cheio é o motivo deste cartão. Simulei a falta de espaço com o limite de tamanho de arquivo do processo.
- **Por que bloqueia, mesmo fora das linhas do delta:** a perda está reproduzida, a base segurava essa cópia e a decisão do dono manda o commit não enviado segurar. Eu não vi este caso nas duas rodadas anteriores. Sem os registros, a conferência de sujeira da base também não o via.
- **Correção mínima:** no clone, segurar quando a pasta `worktrees` do git dele não está vazia ou não abre, como a linha 1262 já faz com `modules`. Não depende do `worktree list`.

**A4: a administração da worktree fica fora da varredura.** Severidade baixa; esforço P; mesmo dono.

- **Caminho:** um contêiner com outro usuário deixa o reflog da worktree sem leitura. O `log -g` e o `for-each-ref` saem com rc 0 e sem a entrada, e o `--enviadas` conclui que tudo está no origin.
- **Por que não bloqueia:** o objeto continua no principal até a coleta de lixo do git e dá para recuperá-lo.
- **Limite do que o PR declara:** o corpo diz que esse commit já saía antes. Isso vale no `limpar` e no `varrer` comum (S16 do modelo de ameaças), não no `--enviadas`, que o segura quando consegue ler.
- **Correção mínima:** começar a `fora_da_vista` também pela pasta do git da cópia, que a `sujeira()` já lê, e aplicar ali a regra de arquivo sem leitura.

**As duas correções, testadas num rascunho fora da branch.** Todos os casos do A3 e do A4 passam a ficar, e o clone e a worktree limpos continuam saindo. Dos 151 testes dos dois arquivos de `forge-copia` do PR, falham 2 subcasos de `test_git_da_copia_sem_leitura_segura`, só pelo texto: a cópia fica, com o motivo da worktree ligada no lugar do de leitura. O autor ajusta a ordem ou o texto esperado.

**Teste e mutante:** S7 a S9 no arquivo de testes do PR e um mutante para cada guarda nova.

## Riscos aceitos e ferramentas
- **Aceito pelo dono (2026-12-26 12:53):** a perda do conteúdo dos seis registros.
- **Condição de instalação, não deste merge:** o A12 do modelo de ameaças.
- **Não sondado:** erro de disco no meio da listagem de uma pasta e sistema de arquivos que não informa o tipo da entrada.
- **Ferramentas:** leitura do delta, os 16 testes de `tests/test_forge_copia_gerados.py` (verdes) e sondas em repositórios temporários, sem o privilégio que ignora a permissão. Nenhuma varredura de dependência ou segredo: o delta não traz nenhum dos dois.
