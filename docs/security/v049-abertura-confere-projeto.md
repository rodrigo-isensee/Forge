---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-26
---
# Review de segurança: v049-abertura-confere-projeto (E1.4026, PR 1825)

Aprovado: a conferência pedida está no código, roda antes do primeiro git no projeto e, na dúvida, recusa.

## Gatilhos
Gatilhos: controle do Forge (conferência do repositório na abertura de sessão).

## O que foi conferido
- **Ordem:** a conferência (`bin/forge_sempre_atual.py:854`) é chamada no `modelo()` antes da leitura do `origin`, da busca e da cópia temporária. A recusa sai sem nenhum desses passos.
- **Repositório do projeto:** usa a regra do disco que os hooks já usam (`hooks/_comum.py`, `diretorio_comum`), sem cópia da regra, e confere que o git chega ao mesmo lugar.
- **Filtro na config do repositório:** recusado nos dois escopos do repositório, também quando vem de arquivo incluído ou com o nome da seção em maiúsculas.
- **Falha fechada:** git que falha, estoura o prazo ou não lê a config vira recusa.
- **Registro:** o motivo é texto fixo e passa pelo `resumo`, sem caminho nem valor da config.
- **O que não muda:** projeto comum, worktree dele e filtro só na config do usuário seguem com a branch automática. A abertura segue normal na recusa.
- **Casos de abuso combinados:** exercitados no código entregue, em repositórios de brinquedo, com o resultado esperado em cada um.

Afrouxamento: não. O diff só acrescenta recusa; no teste já existente, entra a resposta do dublê à conferência nova, sem mudar asserção.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. A avaliação de casos além do que este PR se propõe a fechar foi entregue ao Jarvis à parte.

Suíte: CI do head (run 52000662950, `headSha` igual, `success`): suíte 1 a 10, instalação, mutação da spec do diff, bateria e teto de pulados. Pendente só `bateria (espera parecer)`.
- ci: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795 verde

Ferramentas: leitura estática do diff; os 9 testes da classe `ConfereOProjeto` rodados no head (OK) e sondas locais no scratchpad. Sem varredura de segredo nem de dependência: o diff não traz nenhum dos dois.
