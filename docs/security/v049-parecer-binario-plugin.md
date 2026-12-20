---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-parecer-binario-plugin
commit: 41437597f5597b99fff9c1b0b183a8be1e6051ee
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (parecer-binario-plugin, PR 1620, E1.3100, revalidação)

Volta por delta: a rodada anterior (aprovado em 5e6b8797, com o A1 recomendado) fica no git. Delta lido pelo `forge-check parecer delta`: `5e6b8797..41437597`; no domínio, só `hooks/parecer.py` (o resto são testes, specs de mutante, medida do corpus e o fragmento do changelog). O que mudou: `CONTORNO_DO_PRAZO` (hooks/parecer.py:158) recebe o pedido como argumento; no ramo `if motivo:` (hooks/parecer.py:921-924) o comando sai com os marcadores `PEDIDO` e `BASE`, sem metacaractere do shell, e com um pedido só na branch (hooks/parecer.py:926-928) o pedido real vai por `shlex.quote`. Nenhum `<pedido>` nem `<base>` restante em hooks/parecer.py e hooks/_comum.py.

**Afrouxamento real: não.** A decisão do hook não muda: a recusa segue com saída 2 e o mesmo motivo (`R-REVIEW`); o delta só troca o texto do contorno. O segundo bloco usa `forge_check_do_plugin` e `citados` só sob `motivo`, os mesmos do primeiro, e o `git merge` sem resultado gravado não monta contorno (teste novo `test_merge_sem_resultado_gravado_nao_monta_contorno`).

**A1 (recomendado, rodada anterior): fechado.** Sonda repetida (S1, abaixo): com os arquivos `pedido`, `PEDIDO` e `BASE` na pasta, o comando colado roda com os argumentos certos nos quatro casos (um pedido, dois pedidos, base ausente, nenhum pedido) e não cria o arquivo `--ref`. O pedido vem dos nomes em docs/pedidos da branch (`pedidos_da_branch`); com `;`, `$()` ou `<>` no id, chega como um argumento só, sem criar arquivo. Teste do autor que fixa o caso: `test_comando_colado_numa_pasta_com_arquivo_pedido_nao_redireciona`.

Testes: `tests/test_hook_parecer_binario.py` rodado localmente no head, 9 testes OK. CI do head 41437597 verde (run 50653405858: suíte 10/10, mutação das specs do diff, inclusive as duas deste pedido, instalação, Python 3.14), fora `catraca` e `catraca (conferência)`, que esperam o rótulo do dono pela mudança em hooks/parecer.py (`R-CONFORMIDADE`).

## Gatilhos
Gatilhos: hook de portão (hooks/parecer.py), texto da recusa citado para o shell.

## Sondas
- S1 · comando do contorno (hooks/parecer.py:921-928) colado no bash, pasta com `pedido`, `PEDIDO` e `BASE`, forge-check falso que ecoa os argumentos · espera: `pr|p1|--ref|feature/x|--base|develop|`, sem arquivo `--ref` · obtido: igual, sem arquivo novo

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura do delta, sonda local com o shell e a biblioteca padrão, a suíte do CI do head. Sem segredo no delta.
