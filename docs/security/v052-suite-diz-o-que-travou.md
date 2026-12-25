---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-suite-diz-o-que-travou
commit: 04c7de42fc4922d8f75915a313741676e7c9b227
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052 E900.209 (PR 1763)

- ci: 04c7de42fc4922d8f75915a313741676e7c9b227 verde

## Gatilhos
Gatilhos: CI/CD (mecanismo que roda a suíte nas partes do CI; nenhum workflow muda)

## Achados

## Sondas

## Detalhe dos achados
Aprovado, sem achado.

- **A parte que estoura sai vermelha.** O prazo esgotado leva a `FAILED (prazo)` com código 1 (`scripts/suite-partes.py:436`), sem gravar pulados nem tempos. Conferido num repositório de brinquedo com o estouro simples e com falha simulada na medida do tempo, na leitura dos processos (duas formas), na adoção de órfãos e no relato: código 1 nos seis casos. O passo do CI usa `pipefail`, então o `tee` não esconde o código.
- **O encerramento fica na árvore da própria suíte.** Os alvos são os grupos dos filhos lançados e os descendentes deste processo (`scripts/suite-partes.py:94` e `:114`). O PID é traduzido pela linha `NSpid`; nesta estação o `/proc` é de um namespace de fora, e o teste dos netos e do órfão passou assim. Um processo vizinho, em sessão própria, seguiu vivo nas seis sondas.
- **PID reaproveitado:** a lista é montada na hora do encerramento, e o órfão adotado conserva o PID até este processo o recolher. A janela entre ler e encerrar não é zero, mas o prazo só existe no Actions, em máquina descartável; sem caminho realista, não é achado.
- **O registro impresso não expõe nada novo.** Na develop, a parte que termina já imprime no mesmo log o registro inteiro de cada processo (`scripts/suite-paralela.py:662`); aqui saem só os últimos 4000 bytes. O passo da suíte não recebe segredo, o job tem só `contents: read` e o checkout não guarda credencial. Os caminhos que aparecem são os do runner.
- **Comando de workflow:** a anotação só leva nome de unidade do alfabeto seguro (`scripts/suite-partes.py:128`) e tem escape. O registro impresso usa o mesmo canal que já existia, e nada nele muda o código de saída.
- **Afrouxamento real: não.** Na comparação com a develop, entra um limite a mais, que só reprova. A completude, a conferência da árvore, o teto de pulados e o veredito seguem iguais; fora do Actions não há prazo, como antes.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, `tests.test_suite_partes.PrazoDaParte` (3 testes, OK) e as sondas locais descritas acima; a suíte inteira e a mutação do diff passaram no CI. O estouro não foi visto num job real do Actions, só no teste e nas sondas. `gitleaks`, `actionlint` e `zizmor` ausentes nesta estação: o diff não passou por eles aqui.
