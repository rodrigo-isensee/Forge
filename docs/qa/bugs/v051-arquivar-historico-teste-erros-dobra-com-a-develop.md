# FECHADO no head ade50ef8: `test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido` falha sobre a develop com o PR 1404

- Severidade: alta (o head eafbbf2c deixa `bateria` vermelha: `suíte (python 3.12, parte 5/10)`; o merge exige tudo verde)
- Responsável sugerido: autor da entrega (`tests/test_arquivar_historico.py:94-102`)
- Ambiente: head eafbbf2c com `bin/forge_erros.py` da develop e6738ce2 (já com o PR 1404, E2.6); CI run 48820990165, job 150109802525

## Passos
1. Copiar o head, sobrepor `bin/forge_erros.py` de origin/develop e rodar em tests/: `python3 -m unittest test_arquivar_historico`.

## Esperado
Passa: o comando é correto sobre a develop (ponta a ponta no v049 confere).

## Obtido
FAILED, `test_arquivar_historico.py:102`: `depois` traz `exemplo@2026-01-01 09:10#4f9991c2` duas vezes (3 chaves em vez de 2). O teste soma `erros_dos_pedidos(self.raiz)` e `erros_dos_pedidos(outra)`, escrito quando o `forge_erros` da base não lia `arquivo/`; com o do 1404 a raiz já lê o arquivo (a chave do pedido de origem) e a cópia `outra` o conta de novo. Passa local porque a branch ainda tem o `forge_erros` antigo.

## Evidência
Anotação do check-run 150109802525: `assercao test_arquivar_historico...test_erros_lidos_sao_os_mesmos_com_a_chave_do_pedido tests/test_arquivar_historico.py:102`. Reprodução local acima. Correção: `depois = fe.erros_dos_pedidos(self.raiz)[0]` (e tirar a cópia `outra`), com o `forge_erros` da develop na branch (rebase ou merge da develop).
