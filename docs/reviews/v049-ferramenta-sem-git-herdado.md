---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-ferramenta-sem-git-herdado
commit: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-28
---
# Review: v049-ferramenta-sem-git-herdado (E1.4183, PR 1846)

Base `23cffcdeb762cbe27774871376c813407d3d8668`. O revisor não é o autor. Lido o diff inteiro (7 arquivos, só testes e fragmento) e o corpo do PR.

## Parecer
Aprovado, sem achados.

- **Modos de rodar.** Módulo novo, sem `ambiente_git`, rodado com `GIT_DIR`, `GIT_INDEX_FILE` e `GIT_WORK_TREE` herdados. As três somem em `tests.<módulo>`, `tests.<módulo>.<Classe>.<teste>`, `tests/<módulo>.py` pelo `unittest` e `discover -s tests -t .`; na carga do `discover -s tests` inteiro, também. Ficam em `discover -s tests -p <um módulo>`, como o corpo declara. `python3 tests/<módulo>.py` não foi sondado: o corpo o declara fora. O `suite-paralela` e o `suite-partes` lançam os processos depois do `estado_da_arvore`, que carrega o `guarda_git`, e o teste novo cobra que essa chamada tire o `GIT_DIR`.
- **A conferência reprova o módulo sem proteção.** Com o `tests/__init__.py` esvaziado, o módulo novo reprova pelo nome (rc 1, `test_zz_novo carregado com o GIT_DIR herdado`). Com o `tests/__init__.py` do PR, o mesmo módulo passa, porque já está protegido: na prática, a conferência reprova a perda da carga central, não a falta de `import` em cada módulo.
- **O que a conferência antiga pegava.** Nenhum teste saiu: a classe `LeituraEstatica` (chamada direta a `git` sem o ambiente) está intacta e três testes entraram. O `sem_manutencao` antigo tirava também o valor herdado de um dicionário copiado antes da carga do `ambiente_git`; o novo não tira. Na leitura do nível de módulo e de classe de `tests/*.py`, não achei cópia do `os.environ` feita antes dessa carga que leve as `GIT_*` adiante: é diferença sem caso conhecido hoje.
- **As 2 isentas se sustentam.** As duas condições (`novo.get(nome) == valor` e `nome in os.environ`) foram apagadas com a lista `HERDADAS`, então não há linha para mutar. Os mutantes realinhados de `tests/mutantes/v049-testes-sem-git-herdado.json` cobrem o que ficou no lugar: um, a retirada na carga; dois, o valor que o teste define depois. `bin/forge-mutante --cobertura` lista as duas como `isenta` e nenhuma condição sem mutante.
- **Tamanho e regras.** Um comportamento, só em testes; fragmento presente, sem tocar o `CHANGELOG.md`; termos neutros. Nenhuma regra "decidida por: leitura" em `docs/engineering/` alcança o diff.

afrouxamento real: não. A retirada passou de cada `sem_manutencao()` para o processo inteiro e alcança a chamada sem `env=`, que antes ficava exposta; nenhuma conferência saiu.

## Provas
`python3 -m unittest tests.test_ambiente_git`: 37 testes, OK. A suíte e a mutação são as do CI.

- ci: d5b3e0293f2c703c392abbd23f9bfb67b8c76db4 verde
