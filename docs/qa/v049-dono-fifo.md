---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-dono-fifo
commit: b3425323dda9a6a861f500112b29fe738f353aad
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-05
---
# QA: v049-dono-fifo (E1.499, PR 1224)

- ci: b3425323dda9a6a861f500112b29fe738f353aad verde
  `gh pr checks 1224` no head: suíte 1 a 10, instalação, catraca, teto de pulados e verificações longas em pass; só `bateria (espera parecer)` pendente, que depende deste parecer.

## Achados
- A1 (recomendado) bin/forge_dono.py:614 · fd vaza quando o caminho é diretório: os.fdopen levanta IsADirectoryError antes do try/with e não fecha o fd (50 chamadas, 50 fds a mais). Fechar o fd se fdopen falhar.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| FIFO em docs/pedidos não trava e vira aviso (rc 0) | FifoEmPedidos.test_fifo_nao_trava_as_abertas_e_vira_aviso | não regular, sem escritor | passou |
| FIFO nos outros pedidos não trava a busca | FifoEmPedidos.test_fifo_nao_trava_a_busca_nos_outros_pedidos_e_vira_aviso | não regular, sem escritor | passou |
| Quadro ilegível segue virando aviso (mock em os.open) | PerguntasAbertas.test_quadro_ilegivel_vira_aviso | erro de permissão | passou |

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
