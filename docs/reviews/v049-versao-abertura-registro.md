---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-versao-abertura-registro
commit: 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-21
---
# Review: v049 (PR 1640, registro de abertura no doutor)

## Achados
- A1 (recomendado) tests/mutantes/v049-versao-abertura-registro-2.json:1 · as guardas de hooks/doutor.py:354, 356, 384 e 390 morrem por exceção do teste (a ferramenta marca "erro"), não por asserção; um caso pelo principal que confira o arquivo intacto e o erros.log deixaria a morte pelo comportamento.

## Sondas

## Parecer
Aprovado. O diff faz o que o PR-1a pede e nada além: `gravar_abertura` reescreve `.forge/run/abertura` inteira em todo SessionStart, sob a trava e só por `gravar_json`; `marcar_atras_desde` grava a data UTC uma vez só no Stop, depois do `aviso_de_versao_nova` (que atualiza o cache), e relê `em` e `versao` antes de gravar; `ler_abertura` não segue link, não para em fila e limita o tamanho. As duas chamadas novas em `principal` ficam em `try/except OSError` com registro no `erros.log`, então o registro que falha não derruba o diagnóstico nem os avisos.

- Escopo e tamanho (H1): 60 linhas de código em `hooks/doutor.py`, um comportamento; `tests/test_sandbox_controle.py` só acompanha a mudança de contrato (a abertura deixa de ficar nula no SessionStart).
- Commits contra o Entregar do autor: E1.3211 (feat e mutantes) e E1.3214 (volta do CI) presentes; mensagens em Conventional Commits.
- Guardas do diff: `bin/forge-mutante --cobertura --base 7c1ae84bb` rc=0, toda condição nova com mutante declarado; as duas specs rodadas por mim no `commit:`, 16 de 16 mortos, rc=0 (A1 é sobre a qualidade de 4 dessas mortes, não bloqueia).
- Testes que o diff toca: `python3 -m unittest tests.test_doutor tests.test_sandbox_controle`, 163 testes, OK (2 pulados sem bubblewrap).
- Releitura de modelagem do registro: quatro campos fixos, `atras_desde` nulo até a primeira vez, datas em UTC pelo relógio do sistema (D3), sem mesclar o antigo (V1.2c). A releitura dentro da trava no Stop é redundante contra os escritores atuais (todos sob a trava), mas é pedida pela segurança (V1.2d) e é barata.
- Segurança: parecer próprio da `security-engineer` (docs/security/v049-versao-abertura-registro.md), citado sem refazer.
- Critério de reversão no PR: presente (reverter os commits do doutor; não há leitor ainda).

- ci: 68b51bd8d7e3c521269dfb37094b94ec6b7f7cc4 verde
run 50882488401 (CI), 50882488402 (Catraca) e 50882488269 (Obsoletas) concluídos com sucesso no `commit:`; o run do descendente 042b8eb92 (só o parecer de segurança) estava na fila.
