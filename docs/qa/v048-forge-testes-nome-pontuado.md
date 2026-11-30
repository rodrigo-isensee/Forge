---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-nome-pontuado
commit: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-29
---
# QA: v048 forge-testes nome pontuado (E14.559, PR 1033, volta 1, delta)

- ci: 13cb1bcb7c7f8190c64c98389f7186bfd0b932d1 verde

`gh pr checks` do PR (head 13cb1bcb, confere com `gh pr view`): todos os checks concluídos e verdes (suíte 3.12 partes 1 a 5, python 3.14, passos, instalação, verificações longas, teto de pulados, catraca, catraca (conferência), árvore já provada, `bateria (pareceres)` e `bateria (espera parecer)`); os pulados são os do push na develop.

Delta lido com `forge-check parecer delta` (`c4539e3a..13cb1bcb`): `bin/forge-testes`, `tests/test_forge_testes.py`, as três specs de mutantes e a sonda `tests/provas/v048-forge-testes-nome-pontuado-s1.md`.

## Critério → teste → resultado
| Critério (obrigação) | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1 do review: texto que não casa cru não passa pelo `so_codigo` (custo do plano) | test_texto_que_nao_cita_o_nome_nem_e_tokenizado | texto sem o nome; texto com citação lido uma vez | passou; cai no head anterior; M9 morre |
| E14.506 (segue valendo): ponto final, comentário e docstring não contam; citação real conta | test_ponto_final_de_frase_e_comentario_e_docstring_nao_contam | ponto sem identificador; docstring e comentário | passou; M1 e M2 morrem |
| Palavra inteira (`o_test_a` não leva `test_a`) | test_quem_roda_o_modulo_pelo_nome_entra | início de palavra | passou; M8 da faixa morre |
| Texto que o tokenize não lê conta inteiro | test_texto_que_o_tokenize_nao_le_conta_inteiro | fixture quebrada | passou; M3 morre |

## Cenários e resultado real
- Vermelho, `bin/forge-testes --vermelho c4539e3a172373648174db80b8e70f66d578769f --modulos test_forge_testes`, rc=0: `vermelho: base=c4539e3a1723 head=13cb1bcb7c7f módulos=test_forge_testes (restrito por --modulos)`; `revertidos à base: bin/forge-testes, ...` (pareceres e sonda); `test_texto_que_nao_cita_o_nome_nem_e_tokenizado · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=10; prova (asserção)=1`.
- Mutantes, `bin/forge-mutante --processos 2 tests/mutantes/v048-forge-testes-nome-pontuado.json tests/mutantes/v048-forge-testes-nome-pontuado-2.json`, rc=0, `rev=13cb1bcb7c7f`: M1 (450), M2 (452), M3 (464), M4 (471), M5 (471), M6 (470), M7 (470), M8 (463), M9 (452), todos `morreu`.
- M8 da faixa, `bin/forge-mutante --processos 2 --ids M8 tests/mutantes/v048-faixa-forge-testes.json`, rc=0: `M8 · morreu · bin/forge-testes:450`.
- Cobertura, `bin/forge-mutante --cobertura --base c4539e3a172373648174db80b8e70f66d578769f`: a única condição mudada (452) sai `coberta` por M2 e M9; as specs editadas saem como `spec editada`. Nenhuma linha de guarda sem mutante.
- Afetados, `python3 -m unittest tests.test_forge_testes tests.test_testes_tocados`, rc=0: `Ran 214 tests in 751.171s`, `OK (skipped=1)` (o pulado é do sandbox, /proc de outro namespace).
- Sonda S1 refeita por mim (clone com 1 commit que acrescenta `# sonda` a tests/test_pesos_teto.py; `python3 -I <bin> --listar --base HEAD~1`, 3 vezes cada, máquina carregada): merge-base 5beee0a5 1,38 1,39 1,37 s; head anterior 5,19 5,40 5,92 s; head novo 1,73 1,43 1,59 s; rc=0 nos três; md5 da saída igual nos três (`3ad892d5a1464a85fbf018f9c8c4baed`). Os absolutos diferem dos do autor (máquina e carga); a ordem se confirma: o head novo volta ao custo da base, cerca de 3 vezes abaixo do anterior, sem mudar o conjunto.
- Leitura do diff: a regex roda no texto cru e depois no `so_codigo`; como `so_codigo` só troca caracteres por espaço e não cria casamento, o curto-circuito não muda o resultado; o comentário do IMPORTA volta para junto da regex que descreve (sem efeito de código).
