---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-teste-semaforo-rodada-estavel
commit: dbf6d83db0b1d33a67b1cc724ea418f25cd58412
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-23
---
# Review: v049 (E1.3510, PR 1686, teste da vez do semáforo)

Revisor diferente do autor. Diff lido: `1976c763..dbf6d83d`, com `tests/test_semaforo_rodada.py` (+22/-10, um teste só) e o fragmento em `changelog.d/`. `hooks/pesado.py` não muda.

- ci: dbf6d83db0b1d33a67b1cc724ea418f25cd58412 verde

`gh pr checks 1686` no head: tudo em `pass` (suíte 10/10, instalação, passos, verificações longas, teto de pulados, catraca) ou em `skipping`; só `bateria (espera parecer)` está pendente, à espera deste parecer.

## Parecer
Aprovado, sem achados. **Afrouxamento real: não.**

### A causa explica as quedas registradas?
Sim, com um limite. Li os logs de quatro quedas (PRs 1417, 1488, 1617 e 1636): todas caíram no controle, na linha 204, com 0,00025 a 0,00044 s. Eles não trazem o nome da pasta sorteada, então a ligação é por assinatura e frequência, não por leitura direta. Os logs dos PRs 1323 e 1337 não foram lidos.

1. **Mecanismo.** O `replace` de `t1` agia no JSON inteiro. Com `t1` no nome da pasta, o `cwd` do `--rodada` apontava para uma pasta inexistente, `principal` não achava projeto e saía antes da trava. O passo `filho` passava no `< 3` por engano, e a queda só aparecia no controle, como nos registros.
2. **Reprodução, refeita aqui.** Teste da base com `TMPDIR` numa pasta com `t1`: 3 quedas em 3, no controle, com 0,00035 a 0,00047 s. Em pasta neutra: passa.
3. **O tempo separa esta causa das outras.** Sonda no hook do head, sem vez de ninguém: com projeto válido, o `--rodada` leva 0,087 a 0,090 s; com `cwd` inexistente, 0,00025 a 0,00027 s. As quedas do CI estão na segunda faixa, centenas de vezes abaixo da primeira. O `pre` que não pega a vez, a outra hipótese, cairia na faixa de 0,09 s.
4. **A frequência é compatível.** São 7 posições para `t1` num nome de 8 caracteres de 37 símbolos: 7/1369, ou 0,51% por execução. De 08 a 21/12 o workflow CI teve 2.236 rodadas concluídas com sucesso ou falha, o que dá até uns 11 casos esperados. É um teto, porque nem toda rodada chega à suíte.

### O teste ficou igual, mais forte ou mais fraco?
Mais forte. Os limites (`< 3` e `>= 3`), a espera de 4 s e o hook exercitado são os mesmos.

- **Pids diferentes.** Antes, `pre` e `filho` tinham o pid 4242. Sem a guarda de ancestral, `mesma_sessao` bastava para `ocupada` dar falso, e o `< 3` passava sem provar o que diz. Agora o `filho` tem o pid 5151, e só `e_ancestral` o livra da espera. Conclusão por leitura de `ocupada`, `mesma_sessao` e `principal`; não rodei mutante local, por ordem do brief.
- **É também o caso real.** No `--rodada`, `pid_da_sessao` parte do processo que o chamou (a ferramenta), não da sessão que pegou a vez.
- **Nada se perdeu.** O teste antigo não provava `mesma_sessao`: com a guarda de ancestral ligada, o retorno vem antes dela. O controle `outro` segue com pid 5151, fora da cadeia e com outro uso.
- **Asserções novas.** A vez é de (4242, `t1`) depois do `pre` e continua assim depois do `filho`. A primeira impede medir tempo sem vez; a segunda pega o `filho` que tomasse a vez.
- **Condição fixa.** A pasta `t1` põe em toda execução o caso que antes era sorteado. O módulo novo passou aqui com `TMPDIR` com `t1` e neutro (14 testes, OK nos dois).

### Resto do checklist
- Escopo: um teste e um comportamento, dentro do H1. Sem guarda de produção no diff, logo sem mutante a declarar.
- Legibilidade: o evento montado por passo é mais simples que a troca de texto, e a docstring diz o motivo da pasta `t1`.
- Commit em Conventional Commits, fragmento do tipo `Corrigido`, critério de reversão no PR.

### Observação sobre a métrica, sem pedido de mudança no diff
O PR conta 5 quedas registradas (PRs 1323, 1337, 1417, 1488 e 1636). O histórico do pedido traz uma sexta: PR 1617, 20/12, run 50624729935, com 0,00025 s (`docs/pedidos/arquivo/v049-historico-11.md`). A assinatura é a mesma e reforça a causa; o valor de antes é 6.
