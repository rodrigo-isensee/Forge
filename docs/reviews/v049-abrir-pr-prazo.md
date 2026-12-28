---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abrir-pr-prazo
commit: 6d3e40f8aab29da62dfdba342e3126d789e0b115
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049, o prazo estourado da conferência de mutantes vira falta legível (E1.4319, review E1.4337)

## Achados
- A1 (recomendado) bin/forge-abrir-pr:62 · A ajuda pede só prazo de 600 s; `skills/qa-testing/comandos.md` diz que o primeiro plano corta entre 180 e 600 s e manda o comando longo com `run_in_background` e `rc=` no log. Citar esse caminho na ajuda evita a chamada cortada.

## Parecer
Aprovado no PR 1913, com um achado recomendado.

- ci: 6d3e40f8aab29da62dfdba342e3126d789e0b115 verde

afrouxamento real: não. O estouro do prazo já impedia o PR, por exceção; agora impede por falta, com o mesmo código de saída 1 e sem chamar o `gh`. O prazo segue 300 s, sem opção nem variável de ambiente que o mude. Nenhuma conferência, regra, asserção ou mutante existente saiu.

## O que o brief pediu para conferir
| Ponto | Conclusão |
|---|---|
| Só o estouro do prazo é tratado | Atendido. O `except` pega só `subprocess.TimeoutExpired` e o `try` envolve só a chamada do `forge-mutante`. Outro erro, como `OSError`, continua a subir e o `gh` não é chamado; há teste para isso. |
| As outras conferências seguem no mesmo caminho | Atendido. `main` não mudou: a falta entra na mesma lista, e as duas passadas da catraca, o remoto e o conflito rodam depois. O teste do estouro com outras faltas vê as da catraca e do remoto na saída. O conflito não tem caso próprio com o estouro, mas é a linha seguinte, sem desvio. |
| Nada da saída parcial aparece | Atendido. A exceção não é lida; a falta é texto fixo com a constante do prazo. |
| Os 600 s do `--help` batem com o limite dos agentes | Em parte. 600 s é o máximo que a chamada em primeiro plano aceita, então o valor é possível e cobre os 300 s dos mutantes com folga. Não é garantia: a documentação da fábrica avisa que o corte pode vir a partir de 180 s, e a catraca não tem prazo total. O aviso de ver se o PR já existe antes de repetir cobre a chamada cortada. Por isso o achado é recomendado. |

## O que rodei
- `tests.test_forge_abrir_pr_prazo` no head: 9 testes, OK, em 6,9 s.
- `forge-abrir-pr --help`: o aviso sai no fim da ajuda.
- A suíte e a mutação são as do CI do head, incluído o job de `tests/mutantes/v049-abrir-pr-prazo.json`. Isso cobre a rodada de mutantes que o PR declara não ter feito localmente.

O código de produção muda 10 linhas em `bin/forge-abrir-pr`, com um comportamento só. O PR tem critério de reversão e fragmento em `changelog.d/`. Não reproduzi o estouro com a conferência real por 300 s; o PR também o declara.
