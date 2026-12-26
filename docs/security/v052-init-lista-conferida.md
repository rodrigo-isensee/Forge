---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-init-lista-conferida
commit: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-25
---
# Segurança: v052, teste da lista de destinos conferidos do forge-init (E900.258, PR 1770)

Gatilhos: nenhum da lista; parecer pedido pelo brief.

## Achados

## Sondas

## Parecer
**Aprovado.** O diff traz só teste, spec de mutação e fragmento; o programa não muda.

afrouxamento real: não. Nenhum teste, guarda ou limiar da develop saiu nem mudou; o diff só acrescenta dois testes e três mutantes.

- ci: 8852221543bbeba09b2bf7aa51c6969dfcb49aeb verde

### 1. Todo destino criado na árvore do projeto está na lista ou dito como fora?
Sim, comparando a lista com cada gravação de `bin/forge-init`, por leitura:

| Destino | Onde é gravado | No teste |
|---|---|---|
| arquivos do modelo | `bin/forge-init:197-247` e `281-288` | descontados da comparação; a conferência deles é a do laço em `179-184`, mais a `191` para a config |
| configuração local do assistente | `bin/forge-init:202` | na lista, no modo `--sem-versionar` |
| os quatro arquivos da pasta de estado | `bin/forge-init:251-255` | na lista, pela pasta |
| arquivo de versão | `bin/forge-init:261` e `265` | na lista, nos dois modos |
| arquivo de ignorar | `bin/forge-init:293` | na lista, no modo sem opção |
| `.git` | fora da árvore versionada | dito como fora na descrição da classe |

A comparação é de igualdade: destino a mais ou a menos reprova. Projeto anterior ao `.forge/` e `--forcar` não são exercitados, como o PR declara; por leitura, os dois gravam só destinos que já estão na tabela.

### 2. O teste grava só em pasta temporária, com HOME próprio, sem herdar o ambiente?
Sim. Projeto, HOME, temporários e alvos dos links ficam sob uma pasta de `mkdtemp`, apagada no fim. O ambiente é montado do zero e só o `PATH` vem de quem roda; a configuração de git global e a de sistema ficam desligadas. O programa roda com `--sem-sandbox`, sem entrada e com prazo. A comparação cobre também o HOME do teste, então um arquivo novo ali reprova.

### 3. O corpo do PR e o teste revelam algo que não deviam?
Não. Não há segredo, dado pessoal, nome de projeto nem caminho de máquina. Os limites declarados no PR são os da cobertura do teste.

## Provas e limites
- **Testes rodados aqui:** a classe nova, a classe vizinha de recusa de link e a leitura estática do ambiente de git: 24 testes, verdes, e a cópia seguiu limpa.
- **Suíte e mutação:** lidas no CI do commit revisado; as dez partes da suíte e a perna de mutação desta spec estão verdes.
- **O que o teste mede:** arquivo ou link que passa a existir. Ele não compara o conteúdo do que já existia nem pasta vazia.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do código e os testes do diff. Nenhuma varredura de segredo rodada aqui; vale a do CI.
