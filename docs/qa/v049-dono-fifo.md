---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-dono-fifo
commit: abc64651f30e37e3a126e67375acd61e8437565d
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-05
---
# QA: v049-dono-fifo (E1.499, PR 1224)

- ci: abc64651f30e37e3a126e67375acd61e8437565d verde
  Check-runs do commit abc64651 (API do GitHub): suíte 1 a 10, bateria (python 3.14), verificações longas, instalação, catraca, teto de pulados e bateria (pareceres) em success. O PR 1224 está em rascunho e o head dele agora é o f2731de6 (só parecer de review, CI na fila).

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FIFO em docs/pedidos não trava e vira aviso (rc 0) | FifoEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso | não regular, sem escritor | passou |
| FIFO nos outros pedidos não trava a busca | FifoEmPedidos.test_fifo_nao_trava_a_busca_nos_outros_pedidos_e_vira_aviso | não regular, sem escritor | passou |
| Quadro ilegível segue virando aviso (mock em os.open) | PerguntasAbertas.test_quadro_ilegivel_vira_aviso | erro de permissão | passou |
| Diretório `x.md` avisa e não vaza descritor (A1 da 1ª rodada) | DiretorioEmPedidos.test_diretorio_nao_vaza_descritor; DiretorioEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso | diretório no lugar de arquivo; 50 chamadas, contagem de /proc/self/fd | passou |

## Cenários e resultado real
Vermelho antes do verde (`bin/forge-testes --vermelho origin/develop --modulos tests.test_forge_dono`, saída 0):
```
vermelho: base=5a46ed6f307c head=b3425323dda9 módulos=test_forge_dono (restrito por --modulos)
tests.test_forge_dono.FifoEmPedidos.test_fifo_nao_trava_a_busca_nos_outros_pedidos_e_vira_aviso · H=ok · B=falha · prova (asserção)
tests.test_forge_dono.FifoEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso · H=ok · B=falha · prova (asserção)
tests.test_forge_dono.PerguntasAbertas.test_quadro_ilegivel_vira_aviso · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=113; prova (asserção)=3
```
No head: `python3 -m unittest tests.test_forge_dono`, 116 testes, OK.

Bordas rodadas à mão na minha cópia, com prazo de 8 s por chamada de `cmd_abertas`:
- FIFO como KANBAN.md: não trava, mas sai sem aviso (o guarda `is_file()` filtra antes de `_ler_com_teto`); a lista das abertas sai correta. Pulo calado fora do escopo do diff, sem teste.
- Diretório `x.md`: aviso `IsADirectoryError`, não `OSError` (a premissa do brief não vale: o `os.fdopen` falha antes do `fstat`); rc 0, as demais perguntas saem. É o caminho do A1.
- Arquivo que some entre o glob e o open: aviso `FileNotFoundError`, rc 0.
- Link para FIFO e link quebrado (em pedidos e no quadro): pulados pelo `is_symlink`, sem travar.
- Dispositivo (`/dev/zero`) direto em `_ler_com_teto`: `OSError ... não é arquivo regular`, sem ler.

Linha 615 (`bin/forge-mutante --cobertura --base 5a46ed6f`): `coberta · bin/forge_dono.py:615 · tests/mutantes/v049-dono-fifo.json:M1 · declarado, não provado`. Cobertura declarada, não provada por execução: nenhum mutante rodou nesta máquina (a mutação grande fica no CI). Por raciocínio, sob M1 o FIFO sem escritor lê vazio com O_NONBLOCK, não levanta e o aviso some, então os dois testes de FIFO caem; a prova por execução fica com o CI. M2 e M3 seguem o mesmo raciocínio (sem O_NONBLOCK o open trava e o prazo de 10 s reprova; `return ""` tira o aviso).

Mutantes: não rodados aqui, por ordem do brief.


## Revalidação do delta b3425323..abc64651 (volta 1 do autor)
`forge-check parecer delta` listou bin/forge_dono.py, tests/mutantes/v049-dono-fifo.json e tests/test_forge_dono.py; o head f2731de6 só soma o parecer de review sobre o abc64651.
- A1 da 1ª rodada: resolvido. `_ler_com_teto` confere o tipo por `os.fstat(fd)` antes do `os.fdopen` e fecha o fd em toda falha (`except BaseException: os.close(fd); raise`). Diretório agora sai `OSError: não é arquivo regular` (o aviso diz OSError, como o brief previa), rc 0.
- Vermelho antes do verde do delta (`bin/forge-testes --vermelho b3425323 --modulos tests.test_forge_dono`, FORGE_SUITE_PROCS=1; `vermelho: base=b3425323dda9 head=f2731de61075`): `DiretorioEmPedidos.test_diretorio_nao_vaza_descritor · H=ok · B=falha · prova (asserção)` e `DiretorioEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso · H=ok · B=falha · prova (asserção)`; `contagem: não prova (passa na base)=117; prova (asserção)=2`. O `DiretorioEmPedidos.test_fifo_nao_trava_a_busca_nos_outros_pedidos_e_vira_aviso`, herdado de FifoEmPedidos, passa na base: não prova o delta, só repete o caminho da busca.
- No head: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_forge_dono`, 119 testes, OK.
- Linha 615 (`bin/forge-mutante --cobertura --base 5a46ed6f`): `coberta · bin/forge_dono.py:615 · tests/mutantes/v049-dono-fifo.json:M1 · declarado, não provado`; com `--base b3425323` a saída é a mesma (o M1 foi reescrito para o `fstat(fd)` novo). Provada por execução: não, porque nenhum mutante rodou aqui (ordem do brief; a mutação grande fica no CI). Por raciocínio: sem a conferência de tipo, o FIFO sem escritor lê vazio (O_NONBLOCK) e o aviso some, e o diretório só cairia no fdopen; o `DiretorioEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso` cai na base, onde a conferência vem depois do fdopen e a mensagem é outra, então ele guarda o ponto. O M1 segue declarado, não provado, até o CI rodá-lo.
- M4 (`os.close(fd)` trocado por `pass`) está declarado com o teste de vazamento, que cai sem o fechamento (mesmo efeito visto na base: descritores a mais). Não rodado por execução.
- Bordas do delta: FIFO e atalho para FIFO seguem como na 1ª rodada (sem travar); arquivo que some segue `FileNotFoundError`, rc 0, sem vazamento novo (o erro vem antes de haver fd); dispositivo segue `não é arquivo regular`.
