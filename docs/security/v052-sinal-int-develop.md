---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-sinal-int-develop
commit: 7698410456a3d9c7a887cc8f17636bc5ae008ff2
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, E900.1781 (PR 2096)

Aprovado, sem achados. O diff muda um arquivo de teste e a entrada do changelog; o atalho `jarvis-forge` não foi tocado.

Gatilhos: nenhum (só teste e changelog).

- ci: 7698410456a3d9c7a887cc8f17636bc5ae008ff2 verde

## Achados

## Sondas

## Respostas às perguntas
1. **O sinal vai só ao grupo do processo que o teste criou?** Sim. O atalho abre em sessão própria, então o grupo tem o número dele (`tests/test_jarvis_forge_sinal.py:144-146`). O INT vai a esse grupo enquanto o atalho está parado, vivo e ainda não recolhido (`:268-272`), de modo que o número não pode ter passado a outro processo.
2. **Sobra processo rastreado, mesmo quando o teste falha no meio?** Não. Só o atalho é rastreado; os processos que ele cria não são. No caminho normal ele é solto logo depois do sinal (`:272`). Na falha, a limpeza registrada na abertura (`:149`) derruba o grupo dele e o do laço de fundo e recolhe o atalho (`:172-177`), e o vigia de 20 s é cancelado (`:250-251`).

## Há afrouxamento real de controle?
**afrouxamento real: não.** As asserções do caso continuam todas: o `claude` recebe o INT, o atalho segue esperando, o código de saída é 7, a limpeza do fim roda e nada sobra. Muda só o momento do sinal, que passa a ser fixo: com o `claude` aberto e o atalho na entrada da espera. O instante entre a criação do `claude` e essa espera deixa de ser atingido por acaso; nenhum teste o exigia para o INT.

## Provas
- Sonda local, 4 rodadas do caso alterado em 3 situações: normal, falha forçada com o atalho parado pelo rastreio e falha forçada depois do sinal. Nas 12 execuções: nenhum sinal a grupo alheio, nenhum processo vivo ao fim e nenhum vigia pendente. A sobra foi medida pelo sinal 0 a cada grupo aberto e pelo fim do cano que todo descendente herda, com um processo vivo de controle para provar que a medida o enxerga.
- O caso alterado, sozinho, na cópia de revisão: `OK`.
- Suíte: só no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff e do arquivo de teste, e a sonda acima. Suíte e mutação não foram rodadas localmente.
