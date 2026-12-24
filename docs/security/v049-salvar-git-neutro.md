---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-salvar-git-neutro
commit: 6b64779827c99ceccd8a1f92630ac7e2885859eb
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-24
---
# Review de segurança: v049 E1.3858 (PR 1730, salvamento automático sem abrir repositório aninhado)

Gatilhos: controle do Forge (`hooks/salvar.py`, que roda fora do sandbox sobre cópia escrita por agente).

## Afrouxamento real
**Não.** Nenhuma guarda sai nem perde alcance: a lista de configuração permitida (`hooks/salvar.py:31-35`) e as opções fixas do git (`:26`) não mudaram, e a leitura do estado, a conferência e o commit fazem menos do que antes. Em `bin/forge-testes`, a regra nova do hook contém a regra larga de `hooks/` que valia para ele e acrescenta dois testes; nenhum teste sai.

## O salvamento ainda executa o que a cópia define?
Não, nos casos conferidos.

- **Configuração da cópia:** `config_permitida` (`:57`) só aceita chave de uma lista fechada. Seção `hook.*`, filtro, conversor de diff, inclusão, assinatura e configuração por worktree ficam fora dela, e a cópia é recusada antes de qualquer comando que leia o conteúdo. Conferi 12 variações, com maiúsculas também: nenhuma executou e nada foi gravado.
- **git 2.55 ou mais novo:** a recusa é por lista do que pode, não do que não pode; por isso vale para chave de `hook.*` que esta versão ainda não conhece. A máquina tem o 2.53: a recusa foi executada aqui, o comportamento do 2.55 não.
- **Repositório aninhado:** o estado (`:127-128`), o `add` (`:145`), a conferência (`:163`) e o commit (`:164`) não o abrem. Comparei o head com a base em repositórios descartáveis: três montagens que na base abriam o aninhado não o abrem mais.
- **Configuração do dono da máquina:** segue valendo, como antes. Ela não é da cópia.

## Perde trabalho calado?
Este PR não cria caminho novo de perda.

- O que a base salvava segue salvo: arquivo mudado, apagado, novo já no índice e troca de commit do aninhado. Um caso melhora: a troca de commit de aninhado marcado para ser ignorado, que a base pulava sem avisar, agora é gravada.
- O conteúdo fora de commit dentro do aninhado não é salvo, como já não era. Se nada mais foi salvo, há agora uma linha no `salvar.log` (`:155`); se outro arquivo foi salvo, a linha não o menciona (A1).
- Erro do `add`, da conferência ou do commit continua indo ao `erros.log`; nada é dado como salvo sem ter sido.
- Arquivo não rastreado segue de fora, limite já declarado no texto do hook.

## Achados
- A1 (recomendado) hooks/salvar.py:174 · não explorável: quando há arquivo salvo e, no mesmo escopo, aninhado com conteúdo fora de commit, a linha do log não cita o aninhado; a base também não citava. Correção: acrescentar à linha o aviso de `nada_salvo`. Vale o mesmo para a linha 168.

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodados aqui: os 14 testes novos, OK, e as sondas de configuração e de aninhado, no head e na base. No CI do head: suíte 10/10, instalação e mutação das três specs verdes. Varredura de segredo e de dependência à parte: não se aplica, o diff não toca nenhuma das duas.

- ci: 6b64779827c99ceccd8a1f92630ac7e2885859eb verde
