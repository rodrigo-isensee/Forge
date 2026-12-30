---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-lista-fechada-sem-rede
commit: d2350b975199a1312290c6982973e8fbddd3d847
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, E900.1109 (PR 2005)

Aprovado, sem achados. Com o `origin` configurado e sem resposta, a leitura da lista fechada passa a recusar e diz o que fazer. A mudança só acrescenta recusa e atende a M10.2 (ADR 0019, E9, parte 2) para esse caso.

Gatilhos: controles do Forge (leitura que decide se o parecer em arquivo vale; `bin/forge_pareceres.py`).

- ci: d2350b975199a1312290c6982973e8fbddd3d847 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O `origin` que não responde recusa?** Sim (`bin/forge_pareceres.py:599-603`). Vale para endereço inalcançável, `origin` sem endereço, config ilegível e `origin` definido por inclusão ou na config da worktree. Quem consome a leitura trata a recusa como reprovação: o `pr` em `bin/forge-check:2567-2568` e o `parecer agregar` em `bin/forge-check:5295-5297`, que nada grava.
2. **A cópia sem `origin` configurado?** Segue como na develop, sem mudança neste PR: vale o ref local. Não é regressão. O fechamento não depende só dessa leitura: ele lê a develop no servidor e para se não consegue (`bin/forge-fechar:1912-1916`), e o passo 3b decide pela base conferida ali (`bin/forge-fechar:3308`).
3. **A recusa mostra endereço com senha?** Não. O texto é fixo, sem endereço nem saída do git (`bin/forge_pareceres.py:601-603`), e o aviso de rede que pode acompanhá-la traz só a parte fixa do nome da chave. O comando que a mensagem sugere também não mostrou a senha nos casos provados.

## Há afrouxamento real de controle?
**afrouxamento real: não.** O diff de produção acrescenta uma recusa e não tira nenhuma; com resposta do servidor ou sem `origin`, o resultado é o de antes. Os testes existentes que mudaram trocam "dormente" ou "ref local" por recusa, e as asserções de que nenhum programa da cópia roda continuam. O caso protegido pela spec de mutação anterior passou para o teste novo, com a mesma guarda.

## Provas
- Comparação da versão da develop com a do PR em repositórios descartáveis: `origin` que responde, sem resposta, ausente, por inclusão, na config da worktree e pasta fora de repositório. As únicas diferenças foram recusas novas, todas com `origin` configurado e sem resposta.
- Endereço com senha falsa em https, http e ssh, com e sem proxy na config da cópia: a senha não apareceu na recusa nem no aviso; no comando sugerido, conferido com o proxy, também não.
- `tests/test_lista_fechada_sem_rede.py`: 7 testes, `OK`, na cópia de revisão.
- Suíte e mutação das duas specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, a comparação acima e o teste novo. Suíte e mutação só no CI.
