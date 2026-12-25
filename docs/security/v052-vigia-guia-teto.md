---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-vigia-guia-teto
commit: 93953f7d0989121c43267736add3e0e240617552
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Review de segurança: v052, PR 1769 (E900.217, parecer da E900.239)

## Gatilhos
Gatilhos: nenhum. O diff tem o guia, um teste, uma lista de mutantes e o fragmento; o parecer foi pedido pelo brief.

## Parecer
Aprovado, sem achado.

afrouxamento real: não. Comparado com a develop, nenhum script, limite, trava, regra ou teste existente mudou. O teto de leituras já estava em `bin/forge-vigiar-ci:67`; o guia só passa a descrevê-lo.

### As perguntas do brief
**1. O próximo passo é seguro para quem o segue?** Sim. Os dois comandos do guia (`gh pr view 123 --json mergeable` e `gh run list --branch <branch>`) só leem: não mesclam, não enviam, não disparam o CI e não custam. O guia não manda contornar trava nem mesclar sem check; manda corrigir a causa e lançar o vigia de novo.

**2. Saiu alguma orientação de espera ou de conferência?** Não.
- **Sem check não é verde:** saiu a frase "rollup vazio é pendente". No lugar dela, o guia diz que o vigia para com `fim=erro` e código 2, e que o CI não nasceu. É o que o script faz (`bin/forge-vigiar-ci:280-283`).
- **Espera com check do CI presente:** segue sem teto, dito no texto novo.
- **O resto da seção não mudou:** exigido só conta em success, conflito sai antes do rollup, verde só com o PR mesclável e nome de espera nunca cobre o exigido.

**3. O teste sai para a rede ou grava fora da pasta temporária?** Não sai para a rede, não abre subprocesso e não grava dado. As leituras do PR, das regras do destino e do piso, e o caminho do batimento, são trocadas por dublês (`tests/test_vigia_guia.py:34-38`). A única gravação vista é o cache de bytecode do próprio interpretador, em `__pycache__`, ignorado pelo git, igual em qualquer teste que carrega um módulo.

**4. Há afrouxamento real?** Não, pelo motivo acima.

### Provas
- Teste do diff na cópia de revisão: 2 testes, `OK`.
- O mesmo teste com registro de eventos do interpretador (rede, subprocesso, gravação, troca de nome e remoção de arquivo): 0 eventos com o cache de bytecode desligado; com ele ligado, só os do cache.
- Checks do commit revisado: suíte, mutação da lista do diff, instalação e catraca concluídos e verdes; os pulados são os jobs só do push na develop e a cobertura informativa.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Leitura do diff e do script, e o teste do diff; a suíte inteira e a mutação valem pelo CI.

- ci: 93953f7d0989121c43267736add3e0e240617552 verde
