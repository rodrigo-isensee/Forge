---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-limpar-reflog
commit: 748e71af3288097dd03708df617a0ff8c3172b48
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-29
---
# Review de segurança: v052, limpeza de clones que lê o reflog (E900.744, PR 1941, terceira passada)

**Veredito:** aprovado, sem achado aberto. O bloqueante da segunda passada está resolvido.

afrouxamento real: não. A conferência do reflog só ficou mais estrita: o sha tem o tamanho do formato do repositório e o byte nulo segura o clone. Nenhum motivo para o clone ficar saiu.

Gatilhos: nenhum da lista da R-SEGURANCA; o parecer foi pedido pelo risco de perda de trabalho.

- ci: 748e71af3288097dd03708df617a0ff8c3172b48 verde

## Delta lido
De e33228a28bd7e59cebba1a3b90a31984cc8d5884 ao Revisar-sha, fora o que veio da develop: `bin/forge-fechar`, o teste e uma spec de mutação dele, e o fragmento do changelog. A junção com a develop não mexeu em `bin/`, `tests/`, `hooks/` nem `scripts/`.

- **A2 (segunda passada): resolvido** (`bin/forge-fechar:1112`, `:1113` e `:1118`). A mesma sonda, apontada para este head, deixa o clone no lugar nos quatro casos; no head anterior, usado de controle, o clone sai nos quatro.
- **A1 (primeira passada): segue resolvido.** As sondas das duas passadas anteriores passam todas neste head.
- **Formato que o git não informa:** vale o tamanho de 40. O clone de repositório sha256 fica, com o git falhando, calado ou dando outra resposta; no de sha1, o conteúdo só do reflog e o sha de tamanho errado seguram o clone.
- **Ferramenta da conferência que falha** (`tr`, `cmp` ou `tail`): o clone limpo fica, com o aviso; com as ferramentas boas, sai.
- **Legítimo:** o clone sem nada único sai, em sha1 e em sha256.

## CI e mutação
No Revisar-sha, a suíte (10 partes), a instalação, a catraca e a mutação das cinco specs do diff passaram; pendente só o check que espera o parecer. Aqui rodou `tests/test_fechar_limpar_clone.py`: 79 testes, todos verdes. O shellcheck do script não aponta nada.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código, shellcheck e sondas locais, só em repositórios descartáveis; a suíte e a mutação não rodaram aqui.
