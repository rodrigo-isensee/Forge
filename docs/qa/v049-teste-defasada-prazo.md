---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-teste-defasada-prazo
commit: 5258c358aa5f35c6f9d8cab372415af958cea59d
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-28
---
# QA: PR 1908, prazo dos testes da ferramenta defasada (v049 E1.4314)

Veredito: a classe não cai mais por um comando lento abaixo de 300 s e um comando travado continua a derrubá-la.

Diff revisado (`6430cd18101d..5258c358aa`): `tests/test_forge.py` e `changelog.d/v049-teste-defasada-prazo.md`. Nenhum código de produção, hook, configuração ou CI mudou.

- ci: 5258c358aa5f35c6f9d8cab372415af958cea59d verde

Check-runs do head revisado: todos concluídos com sucesso, fora cinco pulados (push na develop e cobertura informativa). No `gh pr checks 1908` lido antes dos outros pareceres, só `bateria (espera parecer)` estava pendente.

afrouxamento real: não. O que mudou é o prazo do subprocesso de um teste (60 s para 300 s). Nenhuma asserção, hook, portão ou passo de CI saiu ou mudou, e um teste entrou. Muda só a tolerância do teste: um comando que leve entre 60 s e 300 s antes reprovava a classe e agora passa. Nenhum critério pedia medir tempo com esse prazo.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| CA-1: máquina carregada não derruba o teste | CT-01 | logo acima do prazo antigo (65 s) | passou; vermelho na base |
| CA-2: comando travado ainda derruba | CT-02, CT-03 | máximo de 300 s | passou |
| CA-3: as outras classes do arquivo não mudam | CT-04 | `n/a` | passou |

## Cenários e resultado real

Cópias descartáveis da base e do head (`git archive`), com o `forge-check` da classe atrasado de propósito por `sleep`, sem gerar carga. Teste usado: `test_delta_so_avisa_nos_projetos`, de uma chamada.

- CT-01, atraso de 65 s: base, `TimeoutExpired`, `FAILED (errors=1)` em 60,1 s; head, `OK` em 65,9 s.
- CT-02, comando que não volta (atraso de 100000 s), head sem alterar o teste: `TimeoutExpired`, `FAILED (errors=1)` em 300,1 s.
- CT-03, `test_comando_travado_derruba_o_teste` contra quatro alterações feitas à mão na cópia:

```
sem timeout na chamada | rc=1 | AssertionError: TimeoutExpired not raised ; FAILED (failures=1)
timeout fixo de 60 | rc=1 | AssertionError: TimeoutExpired not raised ; FAILED (failures=1)
constante None | rc=1 | TypeError: '<=' not supported between instances of 'NoneType' and 'int' ; FAILED (errors=1)
constante 301 | rc=1 | AssertionError: 301 not less than or equal to 300 ; FAILED (failures=1)
```

- CT-04, árvore sintática dos nós de topo de `tests/test_forge.py`, base contra head: 190 e 190, nenhum entrou ou saiu, só `FerramentaDefasadaNoProjeto` mudou.
- Classes alcançadas pelo diff, `FerramentaDefasadaNoProjeto` e a filha `HookParecerGuardaDaVersaoNoProjeto`: `Ran 25 tests in 56.416s`, `OK`.

Vermelho antes do verde: a mudança e o teste estão no mesmo arquivo e o módulo inteiro é pesado, então não rodei `forge-testes --vermelho`. A alteração `timeout fixo de 60` do CT-03 repõe a chamada da base e deixa o teste novo vermelho; o CT-01 mostra o sintoma na base.

Mutação: o pedido não tem spec para este diff, que não muda linha de guarda; o job `mutação (specs do diff)` do CI passou.

## Observações, sem cartão
- A filha herda o teste novo, que roda duas vezes (cerca de 1 s a mais).
- Os 300 s valem por chamada: num travamento real, as chamadas em `subTest` somam o prazo uma a uma. O resultado segue vermelho; o PR declara o critério de reversão.
