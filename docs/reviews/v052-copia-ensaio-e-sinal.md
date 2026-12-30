---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-copia-ensaio-e-sinal
commit: 7e47f17f150b4cd13039dbf2d360466eacf8ce41
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-30
---
# Review: v052, E900.1006 (PR 1993)

## Achados
- A1 (bloqueante) bin/forge-copia:1824 · sem PR na branch, o ensaio ainda grava na cópia: o `fim_do_item` roda fora do `ensaio` e chama o `forge-check vazio`, cujo `merge-tree --write-tree` deixa objeto solto. Reproduzido no `limpar --seco` (S1). Contradiz a ajuda nova (linha 101: "nem objeto nem ref nova na cópia").
- A2 (recomendado) bin/forge-copia:1656 · `status =[` perdeu o espaço depois do sinal de igual; a base tinha `status = [`.

## Sondas
- S1 · `forge-copia limpar <cópia> --seco`, branch enviada sem PR, develop um commit adiante · espera: nenhum arquivo novo na cópia · obtido: rc 2 e um objeto novo, `.git/objects/c7/5522d5581b1dfc66d1abf73466a28e80c4432d`

## Parecer
Reprovado por um ponto. A parada está certa, e a busca do PR mesclado no ensaio também. Falta o outro caminho do ensaio que escreve.

### A1: o que falta
- **Quando ocorre:** a cópia está limpa e com tudo na origem, a branch não tem PR e a develop andou. É o estado comum de um item enviado antes de abrir o PR.
- **Origem:** o caminho já existia na base; o diff não o criou. Bloqueia porque o objetivo da entrega é o ensaio não gravar nada, e a ajuda nova afirma isso sem ressalva.
- **Alcance:** o `varrer --seco` chega ao mesmo `fim_do_item`. Na sonda ele rodou depois do `limpar --seco`, com o objeto já gravado, e por isso não mostrou arquivo novo; nele a gravação é por leitura.
- **Cuidado no conserto:** pôr o `fim_do_item` dentro do `with` não basta. O `git()` do `bin/forge-check` descarta as variáveis `GIT_*` herdadas, de propósito, e o `GIT_OBJECT_DIRECTORY` não chegaria ao `merge-tree`. O desvio precisa chegar por outro meio, sem abrir essa limpeza do ambiente para todos os comandos.
- **Teste que falta:** um `lado_a_lado` com a branch enviada, sem PR e a develop adiante. Os casos atuais do `Ensaio` têm sempre um PR no `gh` falso.

### A parada
- **Escolha dos processos:** só descendentes, pela árvore do `/proc`. O teste mantém vivo um vizinho com o mesmo texto na linha de comando. O neto que perdeu o pai continua ao alcance pelo `PR_SET_CHILD_SUBREAPER`.
- **Números do `/proc`:** a posição usada no `NSpid` é a deste processo, e todo descendente tem essa coluna. O módulo passou dentro do sandbox, onde os números de dentro e de fora diferem.
- **Prazo:** um SIGTERM por processo, SIGKILL depois de 3 s e fim aos 6 s, mesmo com processo que não morre. Sem processo aberto, sai na hora.
- **Saída:** pelo mesmo sinal; o Ctrl-C segue como `KeyboardInterrupt`. O `com_teto` continua dono do sinal enquanto roda e devolve o tratador de antes.

### O ensaio e a rodada real
- **Mesmo caminho:** os dois passam pelo `avaliar` e pela `sujeira`; muda só o prefixo que desvia os objetos. O `status` fica sem o desvio, com teste próprio para o repositório aninhado.
- **Ir à rede com os objetos numa pasta temporária:** concordo. Decidir sem buscar daria veredito diferente do real quando o commit só existe no PR. O custo é buscar de novo a cada ensaio.
- **Falha do desvio:** se a pasta de objetos não for achada, a conta de commits falha e a cópia fica.
- **`--refmap=` e `--no-auto-gc`:** valem também na rodada real e não soltam cópia: o sha do PR já entra na conta pelo argumento.

### A spec antiga corrigida
Em `tests/mutantes/v049-copia-apaga-ao-enviar-7.json`, a guarda "o --entregues avalia sem o PR mesclado" passou a apontar para `test_sem_pr_mesclado_nem_gh_na_copia`, que monta a worktree com commit só local e exige que ela fique. A guarda é a mesma, e a mutação dessa spec está verde no CI. O teste citado antes continua na suíte, sem mudança. As outras cinco specs só acompanham o texto novo do código.

### Junção com a develop
Com d46c45daec07da909b47ef1f24f0229377bbc6d6, o `git merge-tree` sai sem conflito. `tests/test_testes_tocados.py` mudou nos dois lados e o CI deste head não tem essa develop: a junção precisa do CI dela.

## Provas
- `python3 -m unittest -q tests.test_copia_ensaio_e_sinal`: 22 testes, OK, em 30,6 s.
- A suíte e a mutação são as do CI; não rodei nenhuma das duas aqui.

afrouxamento real: não. Nenhuma cópia que ficava passa a sair, nenhuma asserção saiu, e a troca do teste dessa guarda a mantém provada.

- ci: 7e47f17f150b4cd13039dbf2d360466eacf8ce41 verde
