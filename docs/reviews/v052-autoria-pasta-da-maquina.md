---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-autoria-pasta-da-maquina
commit: 973cb34c258e230724871ec56d8fc3730c76a55f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052, pasta de estado da máquina na proteção do estado dos hooks (E900.620, PR 1931)

## Achados
- A1 (recomendado) hooks/conformidade.py:5502 · A mensagem da recusa lista entre parênteses o que conta como estado dos hooks e não cita a entrada nova: quem é recusado por `forge/maquina` lê uma lista sem ela. Sugestão: acrescentar `~/.forge/maquina/` à lista.
- A2 (recomendado) changelog.d/v052-autoria-pasta-da-maquina.md:2 · "A leitura segue livre" vale para o caminho literal. A leitura com variável em linha que o hook não modela passa a ser recusada, como já ocorre com `.git/forge/`. Sugestão: dizer "a leitura pelo caminho literal".

## Parecer
Aprovado, com duas recomendações de texto que não devolvem a entrega.

afrouxamento real: não. As duas listas só ganham uma entrada cada, e toda recusa que existia continua. No mutante realinhado, a condição e o teste são os mesmos.

**1. Só as duas listas mudam no hook?** Sim. São duas linhas, em `ESTADO_DOS_HOOKS` e em `ESTADO_NO_TEXTO`. A entrada da primeira é idêntica à da política (`hooks/conformidade.json:60`), que não muda, então o motivo da recusa vem de lá.

**2. Algum programa do Forge passa a ser barrado?** Não encontrei nenhum. Quem grava na pasta são os hooks e os programas do Forge, de dentro do próprio processo, que a guarda não lê. Nenhuma skill ou agente manda gravar ali pela ferramenta de escrita ou por linha de comando. Na comparação entre a base e o head, com casa e pasta fictícias, `forge-pesado`, `forge-copia varrer`, `forge-check parecer publicar` e o `pre-push --suite` seguem aceitos.

**3. O uso legítimo segue livre?** Sim, pelo caminho literal: `ls`, `cat`, a ferramenta de leitura, a busca no código e a mensagem de commit que cita a pasta passam. A leitura com variável em construção que o hook não modela (laço, `$HOME`, saída redirecionada) passa a ser recusada. A mesma forma sobre `.git/forge/run` já era recusada na base, portanto é a mesma proteção, e a mensagem indica a correção (A2).

**4. O mutante realinhado guarda a mesma condição?** Sim. Em `tests/mutantes/v0478-guardas-conformidade-2.json`, o texto procurado acompanha a linha nova e aparece uma vez só no arquivo. A troca continua tirando apenas o config da raiz, mantém a entrada nova, e o teste é o mesmo.

**5. Os testes provam a mudança?** Sim. O módulo novo falha com o código da base e passa no head. Cobre três papéis, quatro ferramentas de escrita, arquivo em subpasta, link simbólico, erro interno e os casos livres.

**Testes rodados aqui:** `tests.test_autoria_pasta_da_maquina`, 3 testes, OK em 9,6 s; com o código da base, vermelho.

**Não verificado:** o custo do hook descrito no PR não foi medido de novo. A suíte e a mutação são as do CI, e as duas specs do diff estão verdes nele.

- ci: 973cb34c258e230724871ec56d8fc3730c76a55f verde
