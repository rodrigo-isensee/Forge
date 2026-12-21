---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-flags-permissao-no-servidor
commit: fb8a608b378e96fb919dee041e33adb721233889
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-20
---
# Review de segurança: v049 (E1.3134, PR 1628, flag de permissão no servidor)

Escopo lido: o diff inteiro de `034ce1de` a `fb8a608b` (3 arquivos, 6 linhas a mais e 1 a menos): `templates/projeto/docs/engineering/feature-flags.md:17`, `tests/test_modelo_flags.py:33-34` e o fragmento `changelog.d/v049-flags-permissao-no-servidor.md`. Nenhum código executável, hook, workflow ou script mudou.

## Gatilhos
Gatilhos: autorização e controle de acesso (texto de modelo que os projetos copiam e que o review lê como regra de flag)

## Veredito
Aprovado. Não há afrouxamento real: a mudança só acrescenta exigência ao tipo `permissão` (avaliação no servidor e autorização conferida em toda requisição, independente da flag) e nada sai das regras do modelo (`feature-flags.md:5-11` intactas). O texto fecha o caminho de ataque que a versão anterior deixava aberto por omissão: um projeto que tratasse a flag de grupo como controle de acesso, ou a avaliasse no cliente, deixaria um usuário autenticado fora do grupo chegar à função alterando o valor no navegador ou chamando a rota direto. A combinação com `feature-flags.md:6-7` (padrão desligada; falha de leitura devolve o padrão) dá falha fechada para a flag de permissão.

Teste: `tests/test_modelo_flags.py:33-34` exige, na linha do tipo `permissão`, as duas frases ("avaliada no servidor" e "não substitui a autorização"); rodei `python3 -m unittest tests.test_modelo_flags -v` na cópia de revisão: 6 testes, OK. A linha anterior ("libera o comportamento só para um grupo.") não casa a expressão, então o teste barra a volta do texto antigo.

Suíte: a suíte inteira roda no CI do head `fb8a608b378e96fb919dee041e33adb721233889` (run 50672067901): todos os checks concluídos e verdes, fora `bateria (espera parecer)`, que aguarda este parecer.

## Riscos aceitos e ferramentas
Riscos aceitos: nenhum. Ferramentas: leitura estática do diff e o teste do módulo; varredura de segredo e de workflow não se aplica (só texto de modelo e teste).
