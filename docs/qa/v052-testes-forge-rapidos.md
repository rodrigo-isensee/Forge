---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-forge-rapidos
commit: be2a278e8d5e5217227dfea4f426107c71631c0c
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, tests/test_forge.py mais rápido (E900.1803, PR 2107)

Passada de QA na E900.1857, por outra instância do papel que escreveu o PR. Diff de Base-sha 300d911c ao head: `tests/test_forge.py` e o fragmento de `changelog.d/`.

- ci: be2a278e8d5e5217227dfea4f426107c71631c0c verde

Lido por `gh pr checks 2107`: só `bateria (espera parecer)` pendente.

**afrouxamento real: não.** Mesmos 747 ids de teste e 2042 asserções da develop, sem skip; o diff não muda asserção; duas recusas quebradas de propósito derrubaram os testes migrados; o projeto copiado do modelo é igual ao do `forge-init` feito na hora.

## Achados
- A1 (recomendado) tests/test_forge.py:771 · o prazo novo de `forge_check` (alarme no filho do fork) não tem teste: nenhum caso cai se ele parar de estourar, e um forge-check travado passaria a segurar a suíte até o prazo do job. Incluir um caso com prazo curto e script que dorme.

## Triagem do achado
Teste de negócio do A1: sim (um travamento gastaria run de CI sem dizer a causa).

## Critério → teste → resultado
O pedido não traz `CA-n`; os critérios são os da etapa E900.1803 ("roda em menos tempo, sem tirar cobertura") e os do brief.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| mesmos testes no Python 3.12 | CT-01 | contagem e ids do módulo | passou, com o limite abaixo |
| não depende da ordem | CT-02 | ordem de classes e métodos; modelo de partida compartilhado | passou |
| recusa segue cobrada | CT-03 | código de saída e mensagem da recusa | passou |
| fork equivale ao subprocesso | CT-04 | prazo, saída, código de saída | passou |
| projeto copiado equivale ao `forge-init` | CT-05 | três combinações de ramo e stack | passou |
| roda em menos tempo | CT-06 | n/a | passou nas três classes; no CI, sem ganho visível |

## Cenários e resultado real

### CT-01: o que o registro do CI mostra
- Run 53257481422 (PR, junção do head em eac75e14) e run 53257101424 (develop em eac75e14), Python 3.12, 10 partes: total de 15261 testes nos dois; 9 partes `OK` e 1 `OK (skipped=1)` nos dois; 16 unidades de `test_forge` nos dois.
- Limite: o registro não imprime a contagem por módulo. Os 747 vêm de listar os testes aqui, sem rodar, no head e no arquivo da develop (igual em 300d911c e eac75e14): 747 e 747, ids iguais; 2042 chamadas `assert*`/`fail*` nos dois; zero `skip*`.

### CT-06: tempo
Soma das unidades de `test_forge` no CI (relógio de parede, 4 processos disputando a máquina):

| Run | Commit | Soma | Sem `Neutralidade` (classe que o diff não toca) |
|---|---|---|---|
| PR 53257481422 | head em eac75e14 | 635,9 s | 508,7 s |
| develop 53257101424 | eac75e14 | 581,3 s | 524,3 s |
| develop 53255611368 | 91186bc8 | 661,3 s | 584,1 s |
| develop 53243922787 | 300d911c | 638,8 s | 575,7 s |

Pelo CI não se demonstra ganho no módulo inteiro: o head fica dentro da variação entre runs da develop (`Neutralidade` deu 127,2 s no PR e de 57 a 77 s na develop). Por classe, no mesmo commit de base: `ForgeCheck` 54,8 para 30,7 s, `HookPrePush` 27,9 para 9,7 s, `PreEnvioDoModelo` 42,4 para 28,0 s.

Medição local das três classes (87 testes), base e head ao mesmo tempo: processador 101,6 s na develop e 46,8 s no head; parede 168,5 s e 89,5 s. Carga da janela (`cpu.stat`, sem PSI): `usage_usec` 95872175615 para 96468631064; `nr_throttled` 192992 para 194189; `throttled_usec` 68021690488 para 68295154551. A máquina tinha outros agentes. Os 20,8 por cento do módulo inteiro informados pelo autor não foram remedidos (o brief limita a três classes).

### CT-02: ordem
`ForgeCheck`, `HookPrePush` e `PreEnvioDoModelo`, em ordem normal e com classes e métodos invertidos, em processos separados:

```
TOTAL normal 87 falhas 0 erros 0 pulados 0 parede_s 70.2 cpu_s 48.0
TOTAL invertida 87 falhas 0 erros 0 pulados 0 parede_s 72.7 cpu_s 46.6
resultados iguais (teste a teste)
```

### CT-03: recusa quebrada de propósito (na cópia, sem commit, restaurada)
- `recusa_do_campo` do `bin/forge-check` sem devolver a recusa do caractere de controle: `MensagemRecusaPorCampo.test_cada_campo_e_nomeado_com_o_caractere_e_sem_o_valor` caiu (rc 1); restaurado, `OK`.
- Recusa "o último parecer não é aprovado" desligada: `ForgeCheck.test_pr_parecer_reprovado_da_propria_branch_reprova` caiu (`0 != 1`); restaurado, `OK`.
- `git status` limpo depois.

### CT-04: fork e subprocesso
- Prazo de 1 s com script que dorme, e com script preso num processo neto: `TimeoutExpired` em 1,0 s nos dois. Chamada seguinte sem prazo não herda alarme.
- Quatro entradas (duas de `docs`, comando inexistente, caminho inexistente) pelos dois caminhos: mesmo código de saída, `stdout` e `stderr`.
- Com `subprocess.run` trocado por uma espia, `forge_check` segue por subprocesso (leitura do diff).
- Diferença anotada: os 18 testes de `BugDoQaSemConferida` rodavam o forge-check com `-I` pelo auxiliar herdado e agora rodam num fork sem as variáveis `PYTHON*`. Nenhum deles afirma isolamento do interpretador, e a classe de origem segue com `-I`.

### CT-05: projeto de partida copiado
`projeto_iniciado` contra `git init` e `forge-init` diretos, para `main` sem stack, `develop` com `python` e `develop` com `node-react`: 49 entradas iguais em modo e conteúdo (fora objetos, índice e hooks do git), mesmo `git status`, nenhum caminho da pasta do modelo na cópia.

## Não se aplica
- Vermelho antes do verde e mutação: o diff não traz teste novo nem regra ou guarda de produção; o brief veda mutação nesta máquina.
- Acessibilidade e permissões: sem tela nem mudança de permissão.
- Suíte inteira: não rodada aqui; vale o CI do head.
