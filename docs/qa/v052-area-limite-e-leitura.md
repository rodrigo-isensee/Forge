---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-area-limite-e-leitura
commit: 49544236cf300a9c2d111568b9e1e2ff4f3ad731
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 3
data: 2026-12-24
---
# QA: v052, E900.84 (PR 1744)

- ci: 49544236cf300a9c2d111568b9e1e2ff4f3ad731 verde

## Achados
- A1 (recomendado) bin/forge-check:7580 · o aviso traz um motivo por vez (atalho, depois tamanho, depois credencial) e no máximo cinco nomes, sem dizer que há mais: com três problemas a pessoa tenta salvar quatro vezes.
- A2 (recomendado) bin/forge-check:7534 · a leitura dupla de cada linha alonga o salvamento de arquivo no limite: 5 MB só de quebras de linha passou de 27 s (base) para 74 a 88 s; de linhas curtas, de 12 s para 25 s.
- A3 (recomendado) bin/forge-check:7582 · a recusa desfaz o que a pessoa tinha preparado no git da área: uma versão preparada diferente da do disco se perde do índice. O disco fica intacto, e a base faz igual.
- A4 (recomendado) tests/mutantes/v052-area-limite-e-leitura.json:9 · três mutantes caem por motivo mais largo que o da guarda: sem `-z` a lista fica vazia; sem a conferência do tamanho o comando quebra; sem a parada da lista só muda o texto do aviso.

## O que a pessoa vê
O aviso diz o arquivo e o que fazer em atalho, tamanho e credencial, e o valor da credencial não apareceu em nenhuma saída. Depois da recusa, o disco, o último commit e o remoto ficam como estavam; o preparado é desfeito (A3). Corrigido o problema, o salvamento seguinte passa.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E900.60: tipo e tamanho antes da busca, com qualquer nome | CT-01 | 5 MiB exatos, 1 byte a mais, acento, quebra de linha no nome, renomeado, raiz da área | passou |
| E900.60: só arquivo comum | CT-02 | atalho para arquivo, para pasta, quebrado e na raiz | passou |
| E900.60: credencial em texto de dois bytes por letra | CT-03 | com e sem marca de ordem, nas duas ordens de byte | passou |
| E900.60: aviso diz o que fazer, sem o valor | CT-03, CT-04 | várias recusas, seis arquivos de uma vez | passou, com A1 |
| Salvar área comum como antes | CT-05 | vazio, binário, acento, apagado, renomeado | passou, com A2 |
| Recusa não perde trabalho e o conserto funciona | CT-04, CT-06 | área nova e área já salva | passou, com A3 |

## Cenários e resultado real
Área, remoto e pasta pessoal descartáveis, pelas fixações de `tests/test_area_git_neutro.py`; comparação com o `forge-check` da base 7d1369bd. A credencial falsa foi montada em pedaços.

- **CT-01.** 5 MiB exatos são salvos; 1 byte a mais é recusado com o nome. A base respondia "link, gitlink ou arquivo grande", sem nome. Nome com quebra de linha sai com um espaço no lugar dela no aviso de tamanho e de atalho, e com `\n` no de credencial.
- **CT-02.** Os quatro atalhos são recusados com o nome.
- **CT-03.** Texto comum e de dois bytes por letra: recusa com arquivo e linha 3 corretos.
- **CT-04.** Atalho, arquivo grande e credencial juntos: três recusas seguidas, nada commitado nem enviado; tirado o último, a área é salva.
- **CT-05.** Vazio, imagem, acento e espaço são salvos.
- **CT-06.** Em área já salva, renomear um arquivo e aumentá-lo recusa; reduzido, salva, e o apagado sai do remoto. Credencial em linha nova recusa na linha 3; tirada a linha, salva.

Acessibilidade e permissões de tela: não se aplicam (saída de linha de comando). A mensagem de leitura que falha manda conferir com o `fsck`, passo que pede alguém técnico.

## Testes e mutantes
- `python3 -m unittest tests.test_area_git_neutro`: 25 verdes.
- `bin/forge-mutante --cobertura --base <Base-sha>`: oito condições cobertas, duas isentas, nenhuma descoberta; as duas isenções conferem com o diff.
- A rodada dos mutantes é a do CI: os quatro jobs de mutação das specs do diff verdes no `commit:`. O motivo de cada queda foi conferido por leitura (A4); o resto cai pela asserção do comportamento que a guarda nomeia.

Vermelho antes do verde (`bin/forge-testes --vermelho 7d1369bd8116 --modulos test_area_git_neutro`):

```
vermelho: base=7d1369bd8116 head=7083e3108413 módulos=test_area_git_neutro (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-area-limite-e-leitura.md, docs/security/v052-area-limite-e-leitura.md
contagem: não prova (passa na base)=8; prova (asserção)=17
```

## Afrouxamento
**Afrouxamento real: não.** Nada acima de 5 MiB entra no que é salvo, atalho segue recusado e a leitura que falha recusa. Há uma diferença medida: o tamanho agora é o do conteúdo gravado, depois das conversões do git, e não o do disco. Um texto de 5,28 MB no disco, com fim de linha de dois caracteres e conversão ligada na preferência pessoal, era recusado na base e agora é salvo com menos de 5 MiB. A descrição do PR declara essa medida.

## CI
No `commit:`, suíte em 10 partes, instalação, verificações longas e mutação verdes.
