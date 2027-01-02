---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-testes-hooks-rapidos
commit: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, test_hooks com os hooks em fork (E900.1853, PR 2113)

## Achados
- A1 (recomendado) tests/test_hooks.py:907 · `hook_no_fork` e o servidor não têm teste próprio: o de prazo (linha 1238) troca o comando do `lancador` e vai por subprocesso. Testar com um script pequeno: prazo vencido, filho morto, neto que segura os tubos e servidor encerrado.
- A2 (recomendado) tests/test_hooks.py:800 · `_filho_do_hook` repete o preparo e o fim do `_filho` de tests/apoio_forge_check_fork.py. Pôr a parte comum numa função do apoio e mover a peça para um módulo de apoio, fora do test_hooks.
- A3 (recomendado) tests/test_hooks.py:956 · Sem código escrito, o resultado é sempre -9: SIGTERM dá -9 (subprocesso: -15) e `os._exit(5)` dá -9 (subprocesso: 5). Nenhum hook faz isso hoje. No fork direto, usar o status do `waitpid`; no servidor, dizer o limite na docstring.

## Sondas

## Parecer
**Aprovado.** Só a preparação dos testes muda. Nas sondas, o hook no fork deu a mesma resposta do interpretador novo em tudo o que os hooks usam hoje, e nenhum processo ficou ligado. Os três achados são de manutenção e não pedem commit novo neste PR.

afrouxamento real: não. Os 287 testes e as chamadas de asserção são iguais na base e no head, e nada em `bin/`, `hooks/`, `scripts/` ou `tests/config.json` muda. As fatias de fixtures seguem por subprocesso.

- ci: 7ece407a6590c45250ae1bd50e1c3ca8029f49d5 verde

Run 53269771044: as 10 partes da suíte, a instalação, a catraca e a mutação das specs do diff verdes.

### O hook vê o mesmo que num interpretador novo?
Um script de sonda rodou por subprocesso, por fork direto e pelo servidor, com o mesmo `LANCADOR`, em Python 3.14.

| Item | Resultado |
|---|---|
| `argv`, `sys.path`, ambiente, pasta atual, sinais, máscara de permissão | Iguais |
| Códigos 0, 1 e 2, saída com texto, `atexit`, erro de codificação, morte por SIGKILL | Mesmo código; o texto só muda nos quadros a mais do traceback |
| Avisos | Mesmo efeito |
| Limite de recursão | 1005 contra 1000; profundidade útil de 995 contra 994 |
| Entrada | Arquivo comum, não tubo |
| Saída de erro | Sem descarga a cada linha: o que não foi descarregado se perde se o filho morre |
| Módulos | Os da biblioteca padrão que o teste já carregou continuam lá |
| Descritores | Um a mais, o 3, que não passa a programa iniciado pelo hook |
| Código por outro sinal ou por `os._exit` | Vira -9 (A3) |
| `sys.exit(256)` e `sys.exit(-1)` | 256 e -1, contra 0 e 255 |
| Linha de execução solta | Não é esperada no fim |

Pela busca em `hooks/`, nenhum hook usa `os._exit`, cria linha de execução ou olha o tipo da entrada. A diferença que mais pesa é a dos módulos: um hook que esqueça de importar um submódulo da biblioteca padrão pode passar no fork. As fatias de fixtures, por subprocesso, cobrem esse caso, e por isso devem continuar fora do fork.

### O servidor de fork
| Caso | Resultado |
|---|---|
| Filho que morre | O teste recebe o código e segue, sem travar |
| Prazo vencido | `TimeoutExpired` em 1,0 s com prazo de 1 s; o filho recebe SIGKILL |
| Neto que segura os tubos | Conta no prazo, como no subprocesso; vencido o prazo, pela leitura, o neto segue vivo nos dois |
| Servidor morto | `BrokenPipeError` na hora; o teste falha e a saída do bloco não trava |
| Fim do bloco | O servidor termina e os descritores do teste voltam ao número de antes |
| Processo do teste morto com SIGKILL | O servidor sai sozinho |

Risco pequeno, por leitura: no servidor, um filho já colhido cujo neto segura os tubos até o prazo recebe o SIGKILL pelo número antigo. Exige que o sistema reuse o número nesse intervalo.

### Vale o que custa?
Sim, e não bloqueia. As classes `SalvarAoParar` e `EscritaPublica` (38 testes) levaram 12,6 s com o fork e 31,3 s sem ele, na mesma máquina, uma medida de cada. O ganho do módulo inteiro, 10% a 14%, é do autor e não foi medido aqui.

O corte simples é o A2: reduz a repetição sem perder ganho. Tirar o servidor e deixar só o fork direto cortaria cerca de 50 linhas, mas devolveria ao subprocesso os testes que usam pool, como o de paridade da `EscritaPublica`.

### O que não foi verificado
O módulo inteiro não rodou aqui; vale o CI. O texto do registro do CI não abriu no sandbox, e a leitura foi a dos checks. Fora do Linux, nada foi rodado.
