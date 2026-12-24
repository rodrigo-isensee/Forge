---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-rodada-erro-interno-sem-vez
commit: a30c37d8796b1c2b6815ba4b82148a79551d9e13
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-24
---
# Review: v049 (erro interno no --rodada do pesado sai sem a vez, PR 1706, revalidação)

Etapa E1.3738. Delta lido: 1ce318e82..a30c37d87, em `hooks/pesado.py` (+4/-3), `tests/test_hooks_pesado.py` e as duas specs de mutação do pedido. O resto do intervalo são pareceres. A rodada anterior (E1.3722, aprovada no 1ce318e82) fica no git.

## Parecer
Aprovado, sem achado novo.

### O registro com vigia segue o padrão do caminho comum?
Sim. `hooks/pesado.py:594` chama a mesma `registrar_sob_vigia` que o `executar` usa no erro interno (`hooks/_comum.py:3128`), sem cópia da lógica. As duas diferenças são corretas:
- **Prazo:** fica o padrão de 0,5 s, sem `prazo_da_etapa`. O `executar` só o encurta quando o hook tem prazo próprio, e o `--rodada` não tem.
- **Alarme:** `signal.setitimer` vai direto, sem o `getattr` do `executar`. Não abre caminho para liberar: `hooks/_maquina.py` importa `fcntl` no topo, então um sistema sem alarme já falha antes de pedir a vez.

O vigia desarma o alarme e devolve o tratador anterior por qualquer saída. O prazo vencido (`PrazoVencido`, um `BaseException`) é capturado dentro da própria função, então a execução chega ao aviso e à saída 4.

### Nada além dos dois achados mudou?
Nada. A linha 594 e os imports fecham o achado da segurança (registro que não termina); o teste do erro de outra classe e o mutante dele fecham o do QA (captura sem prova). Na spec que já existia, só o trecho acompanha a linha trocada; guarda e teste são os mesmos. Os auxiliares `quebrar` e `hook` do teste ganharam parâmetro com o valor antigo como padrão.

### Há afrouxamento real?
Não. O hook comum segue liberando no erro interno (ADR 0003), `hooks/_comum.py` não muda, e nenhuma trava, regra ou teste protegido perde alcance.

### Testes e mutantes
- `ErroInternoNaRodada` no head, com a pilha padrão: 8 testes, OK.
- As duas guardas do delta têm mutante em `tests/mutantes/v049-rodada-erro-interno-sem-vez-2.json`, e a mutação das três specs do diff está verde no CI. Não rodei mutação aqui. `forge-mutante --conferir`: trechos no lugar.
- Reproduzi o recomendado que o QA registrou no parecer dele: com `ulimit -s unlimited` no Python 3.14.4, o teste do erro de outra classe falha, porque o JSON aninhado dá JSONDecodeError. É fragilidade do teste, não defeito do hook, que sai 4 também nesse caso. Não repito como achado.

O merge com a `origin/develop` atual sai limpo.

- ci: a30c37d8796b1c2b6815ba4b82148a79551d9e13 verde
Run 51534647681 do próprio commit: suíte 1-10/10, instalação, verificações longas e mutação das três specs verdes. Vermelhos só `bateria (pareceres)` e `bateria`, a segunda só por causa da primeira, que pede este parecer. A `catraca` falhou no primeiro run e passou no seguinte (51534686654).
