---
tipo: revisao-seguranca
contrato: 1
pedido: release-0.51.0
branch: melhoria/release-0.51.0
commit: 1dff868d24aa99bd8509ee61fae140e1175b72ad
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: leva da 0.51.0 contra a main (release-0.51.0 E2.4, PR 1905)

**Aprovado, com uma recomendação.** Lido o diff de `bin/`, `hooks/`, `.github/` e `skills/` de origin/main (8be86ac2140615c58bacd23607089677ea959349) até o `commit:`, a marca, as notas e o corpo do PR. Os 20 PRs da leva têm parecer de segurança próprio, todos aprovados; aqui se julga o conjunto.

- ci: 1dff868d24aa99bd8509ee61fae140e1175b72ad verde

afrouxamento real: sim, por um PR (#1844) e só num teste: ele deixa de reprovar a decisão dos hooks com custo entre 3 e 8 s de CPU. Os hooks e o prazo deles não mudam por esse PR.

## Gatilhos
Gatilhos: hook (`hooks/conformidade.py`), workflow do CI (`catraca.yml`), controles do Forge (`bin/forge-check`, `bin/forge_pareceres.py`), etapa que apaga cópias (`bin/forge-copia`).

## Achados
- A1 (recomendado) hooks/conformidade.py:747 · O casamento de nomes não tem limite de custo. A main já é assim; a leva acrescenta um uso dele. Trocar por um casamento de custo limitado, com teste no prazo de produção que cubra todos os usos. Severidade baixa.

## Sondas

## Detalhe dos achados
- **A1.** Comparei a decisão do hook na main e na leva, por sonda local. O limite já existe na versão em uso, então a 0.51.0 não o cria, e nos projetos as recusas sondadas se mantiveram. Por isso não bloqueia. O detalhe foi ao Jarvis no relatório da etapa. Esforço P. Dono: autor da correção, na versão seguinte.

## Regras afrouxadas da versão

| PR | O que afrouxa | Ordem do dono | O corpo do PR 1905 declara certo? |
|---|---|---|---|
| #1844 | O teste de orçamento de CPU dos hooks aceita custo fixo ou linear entre 3 e 8 s, e um custo quadrático pequeno em textos de mil palavras | aguarda a palavra do dono | sim: diz o que deixa de reprovar, que entrou sem rótulo e que a palavra do dono ainda falta |

O #1844 não conta aqui como aceito nem como falta. Nos outros 19 não encontrei regra retirada. A catraca contra a main, rodada aqui, dá as cinco violações e os seis testes que o corpo lista.

## Como os PRs se juntam
Pela leitura do código, salvo onde digo que houve sonda.

- **Cópias (#1836, #1893, #1895):** não abrem caminho novo.
  - A união de blocos mantém arquivos da cópia abertos enquanto roda, e a limpeza conta isso como uso: uma cópia ainda em união fica.
  - Dividir blocos não iguala o inode, então a conferência de uso não confunde a cópia com o repositório principal.
  - A casa das dependências sai da mesma função na criação e na selagem, e o modelo segue conferido contra a âncora.
  - O destino dentro da pasta de descarte já era aceito na main. A conferência de uso só reduz esse risco, que segue no cartão sugerido no parecer do #1893.
- **Pareceres (#1890, #1901):** as duas recusas vêm antes de qualquer gravação. O reprovado barrado por termo não deixa status, mas também não aprova nada: o exigido continua faltando.
- **Hook (#1898) com os pareceres:** abrir o PR pela ferramenta segue o papel, e publicar segue a conta e a autoria. Um não dispensa o outro.
- **Catraca, fechamento e vigia (#1845, #1889, #1840):** a rodada superada sai com outro nome, que não cobre o check exigido. A promoção só aceita o check da rodada do próprio PR, e o vigia sai incerto, nunca verde, quando o exigido não nasce.
- **Contador (#1891):** a leitura do servidor deixa de usar ssh, credencial e ganchos da configuração da cópia. Só aperta.

## Notas e texto público
O `CHANGELOG.md` e o corpo do PR 1905 não ensinam a contornar controle. Os limites que citam (a limpeza à mão sem conferência de uso, a proteção que o token não lê) são avisos de uso.

## Riscos aceitos e ferramentas
- **Riscos aceitos:** nenhum.
- **Segredos:** nenhuma ocorrência das formas comuns de token e de chave privada nas linhas novas do diff.
- **Lacuna:** as ferramentas de segredos, de dependências, de análise estática e de workflow não estão no PATH.
- **Não verificado:** suíte e mutação à mão (valem as do CI, run 52363000286), a limpeza numa pasta real de cópias e a atualização de ponta a ponta entre as versões.
