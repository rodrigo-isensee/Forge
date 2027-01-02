---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-testes-base-andou-rapidos
commit: ab7034e41bbb1759470f4414d796bb5067101279
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2027-01-02
---
# QA: v052, PR 2100 (test_fechar_base_andou mais rápido)

Etapa E900.1802. Diff sobre d51e6804afecacaec4dc0ffc3378db484eb09198: `tests/test_fechar_base_andou.py` e um fragmento de changelog; nada em `bin/` nem em `hooks/`.

- ci: ab7034e41bbb1759470f4414d796bb5067101279 verde

Afrouxamento real: não. A escolha entre o git real e o falso é feita a cada chamada de `fechar`: o falso fica com arquivo de falha armado e no `--dry-run`. Os 21 nomes derivados cobrem os arquivos de estado que os dois scripts falsos leem. Nenhum teste da classe afirma, fora do `--dry-run`, algo sobre as linhas de git do registro. As asserções não mudaram. Quem copia o método sem herdar a classe segue no falso, como antes.

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.1802: 45 testes antes e depois, nenhum pulado a mais | CT-1 | mesma lista de nomes, 0 pulados | passou |
| E900.1802: ganho de processador acima de 15% | CT-2 | 15% | passou (21%) |
| E900.1802: módulos que copiam o método | CT-3 | cópia sem herança | passou |
| E900.1802: prova da mutação (E900.1796) | CT-4 | mutantes que declaram o módulo | passou |
| E900.1802: sem afrouxamento | CT-5 | arquivo de falha, `--dry-run` | passou |

## Cenários e resultado real
- CT-1: `python3 -m unittest -v tests.test_fechar_base_andou` em cópias limpas de base e head, 3 vezes cada: 45 testes, OK, 0 pulados, nomes iguais.
- CT-2: ordem base, head, head, base, base, head. Processador da base: 84,7, 80,6 e 83,3 s; do head: 66,1, 65,1 e 65,7 s. Mediana 83,3 para 65,7 s (21% a menos; por par, de 19% a 22%). Relógio: mediana 82,0 para 55,5 s.
- CT-2, carga: máquina com outras medições, cota de 4 CPUs, sem `cpu.pressure`. Load de 1 min no início de cada rodada entre 4,4 e 9,4; estrangulamento no cgroup entre 3,7 e 65,3 s por rodada.
- CT-3: `tests.test_fechar_1c_branch_aberta` e `tests.test_fechar_rotulo_perdido`: 20 testes, OK, 0 pulados, na base e no head.
- CT-4: lidos os registros das 12 pernas das specs deste PR na rodada 53245236415 do CI: 51 mutantes, 50 mortos e 1 sobrevivente. O sobrevivente é declarado em teste de outro módulo, cujo caminho de execução este PR não muda. Todos os que declaram o módulo acelerado morreram; um deles por erro do teste.
- CT-5: leitura do diff e dos scripts falsos; S1 e S2.
- Merge com a develop (c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e): limpo.
- Vermelho antes do verde: não se aplica, sem teste novo nem regra nova. Nenhuma suíte inteira nem mutação rodada nesta máquina.

## Sondas
- S1 · nomes de estado lidos pelos scripts falsos do git, contra `GIT_ARMAVEIS` · espera: todos cobertos · obtido: todos cobertos (21 entradas, `falha_` como prefixo)
- S2 · busca por quem herda ou copia `fechar` da classe, na develop · espera: nenhum herdeiro · obtido: nenhum; dois módulos copiam o método e seguem no falso
