---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-abertura-confere-projeto
commit: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-26
---
# Review: v049 (E1.4025, PR 1825, E1.4023)

- ci: bf6fa8b25d67f3da6ed82cb58fe9fd503135f795 verde

Run 52000662950: suíte 10/10, instalação, mutação da spec do diff e teto de pulados; run 52000663066: catraca. Pendente só o check `bateria`, que espera o parecer.

## Achados
- A1 (bloqueante) bin/forge_sempre_atual.py:890 · projeto aberto numa subpasta do repositório perde a branch automática sem linha no registro: o `.git` só é procurado na própria pasta. Reproduzido: na base prepara 1 branch, no head 0, com escopo de projeto e de usuário. Nem o PR nem o changelog declaram
- A2 (recomendado) hooks/doutor.py:234 · a recusa fica como última linha do registro a cada abertura, e o aviso de versão parada passa a dizer "a atualização automática falhou (modelo)" no lugar da causa certa, abertura sem o atalho. Reproduzido. Pular as linhas do modelo ao ler a causa
- A3 (recomendado) bin/forge_sempre_atual.py:894 · o motivo só vai ao registro.log: nada no terminal nem no forge-check diz a quem perdeu a branch que rode o forge-upgrade à mão. Dar uma linha no terminal quando o plugin sobe ou um aviso no forge-check com o modelo atrás
- A4 (recomendado) README.md:91 · o texto ainda promete a branch automática em toda abertura com o plugin acima do modelo; falta dizer quais projetos ficam de fora e o comando à mão

## Parecer
Reprovado por A1. O resto da conferência faz o que o cartão pede, é pequeno e tem teste de comportamento em cada recusa.

### A1: a subpasta
A linha 890 trata como "pasta sem repositório" toda pasta sem `.git` próprio. A subpasta de um repositório também não tem, mas o git a atendia até aqui. O atalho passa a pasta corrente como está (`scripts/jarvis:63`), sem subir à raiz, então o caso chega à ferramenta.

| Sonda (mundo dos testes, mesma entrada) | Base e7d5f2d2 | Head bf6fa8b2 |
|---|---|---|
| plugin no escopo do projeto, aberto na subpasta | 1 branch preparada | 0, sem `falhou:modelo` |
| plugin no escopo do usuário que subiu, aberto na subpasta | 1 branch preparada | 0, sem `falhou:modelo` |

Bloqueia porque é regressão reproduzida e contraria o que o PR e o changelog afirmam: quem não passa tem o motivo no registro. No escopo do usuário a branch só é tentada na abertura em que o plugin sobe, então a tentativa daquela versão se perde.

Conserto: achar a raiz da cópia de trabalho pelo disco (`copia_de_trabalho`, em `hooks/_comum.py`, já existe) e conferir essa raiz; só a pasta sem repositório nenhum acima sai calada. Se a escolha for recusar a subpasta, registre o motivo e declare o caso no PR e no changelog. Nos dois casos, um teste com a subpasta e o mutante da linha. O alcance da conferência na raiz é da segurança (E1.4026).

### Pontos pedidos no brief
| Ponto | Resultado |
|---|---|
| Projeto comum, worktree e filtro só do usuário | seguem como hoje quando a pasta aberta é a raiz da cópia de trabalho; os 3 testes passaram aqui. A exceção é A1 |
| Tempo a mais por abertura | dois comandos git locais: mediana de 5 ms e máximo de 66 ms em 30 medidas, com a máquina carregada (carga 22 em 4 núcleos). Cabe |
| Linha nova no registro | uma a mais por abertura, só no projeto recusado, também com o modelo em dia (reproduzido em 2 e 3 aberturas). O tamanho é limitado, porque o arquivo guarda as últimas 500 linhas. O efeito ruim é A2 |
| Custo para quem perde a branch | cabe: o plugin continua subindo sozinho e o caminho à mão existe. Os casos estão no PR; o changelog cita a regra, sem listar os casos |
| O aviso chega a quem precisa | não: só o registro e o changelog dizem (A3). Não bloqueia, porque o PR declara esse limite |

### Checklist
- Tamanho (H1): 27 linhas de código e um comportamento.
- Reuso: usa `diretorio_comum`, sem regra paralela. A recusa é registrada pelo `extra_modelo` que já existia.
- Testes: rodei `ConfereOProjeto` e a classe `Buscar` tocada pelo dublê, 11 testes, todos verdes. A mutação é a do CI.
- O PR traz critério de reversão e "Por que o existente não basta". O fragmento do changelog existe.

Não verificado: submódulo, pasta git separada e worktree com caminho relativo foram conferidos só pela leitura de `diretorio_comum`, sem sonda.
