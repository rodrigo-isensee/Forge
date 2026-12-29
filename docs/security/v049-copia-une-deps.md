---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-copia-une-deps
commit: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-28
---
# Review de segurança: v049, E1.4341 (PR 1914)

Aprovado, com uma recomendação sem caminho de ataque. Arquivo adulterado, link ou troca na cópia irmã não mudou a cópia nova, o repositório principal nem a própria irmã.

Gatilhos: nenhum da `R-SEGURANCA`; revisado a pedido, por mexer na ferramenta que cria as cópias (`bin/forge-copia`).

- ci: 0c3dfde8a79ffa06ae23e20360dc3bd45d31ebbc verde

## Achados
- A1 (recomendado) bin/forge-copia:804 · não explorável: com a pasta do lockfile da irmã trocada por link, este `stat` segue o link e lê tipo e data de uma pasta de fora (reproduzido). Nada de fora é aberto e a irmã é recusada depois. Ler a data pelo fd de `abrir_sem_link` cumpre o que a docstring diz.

## Sondas

## Defesas com a irmã na frente

| Defesa | Evidência em `bin/forge-copia` | Resultado |
|---|---|---|
| U1 link e arquivo especial | `:801` (cada nível da irmã), `:783` (pasta do lockfile), `:917` (de novo na passada) | nenhum arquivo ou pasta de fora foi aberto; ressalva do `stat` no A1 |
| U2 só a chamada que compara | `unir_arquivo`, sem mudança | única chamada feita nas sondas; quem compara é o kernel |
| U3 conteúdo igual | sem escrita no caminho da união | sha256 da cópia igual ao da instalação sem irmã adulterada |
| U4 só leitura | `abrir_regular` e `SEM_LINK`, sem mudança | nenhuma abertura pediu escrita, criação ou corte |
| U5 fonte sai do código | `:752` (pasta das cópias), `:742` (nomes que ficam fora) | nenhum argumento escolhe a irmã |
| U6 tetos | `:790` (tempo e entradas da busca), `:931` (o mesmo início vale para a união) | a busca gasta do mesmo prazo de 60 s |
| U7 falha só avisa | `:817`, `:919` | código de saída igual |
| U8 a união não dá confiança | `:984` a `:987` | a instalação própria roda antes; a marca do modelo não é gravada; a espera e a conferência dela não mudaram |

## A busca sai da pasta das cópias?
Não para ler conteúdo. Ela lista a pasta das cópias e um nível abaixo, e cada nível abre sem seguir link. Se a própria pasta das cópias, ou a pasta acima dela no projeto, for um link para outro lugar, o `clone` já recusa o destino antes da busca. A exceção é a leitura de tipo e data do A1, que não escolhe a irmã: a pasta por link é recusada na leitura do lockfile.

## Quem poderia abusar
Quem escreve numa cópia irmã pode adulterar arquivos, copiar o lockfile e pôr uma data futura para ser a escolhida. O ganho é nulo: só bloco idêntico é dividido, e o que difere fica como a instalação própria deixou. O pior efeito é poupar menos disco ou gastar o prazo de 60 s.

## Há afrouxamento real de controle?
afrouxamento real: não. O diff acrescenta uma fonte de leitura e um passo depois da instalação que deu certo. Nenhuma recusa, conferência, chave, limite de disco ou código de saída mudou. Nenhuma asserção saiu dos testes que já existiam, e o mutante do corte anterior só teve o trecho realinhado, porque a linha virou função.

## Provas
Sondas com o `clone --instalar` do programa, uma stack falsa e a chamada real ao kernel, em pastas descartáveis; a do escritor chamou só a função da união.

| Sonda | Resultado |
|---|---|
| Irmã com um byte trocado no mesmo tamanho, um arquivo a mais e a marca do modelo | cópia com o conteúdo da instalação; na irmã e nas dependências do principal, conteúdo, modo, dono, inode, links e datas de modificação e de estado iguais |
| Escrita na irmã e na cópia depois da união | a da irmã não chegou à cópia, nem a da cópia ao principal, em arquivos que dividiam blocos |
| Dentro da irmã, arquivo por link, por pipe, e subpasta por link | não seguidos; os dois arquivos se uniram, com o principal como fonte seguinte |
| Irmã, pasta do lockfile ou pasta das dependências trocada por link logo depois da escolha | não abre; aviso, e o principal vale |
| Pasta do lockfile por link já na escolha | irmã recusada; nada de fora aberto; `stat` seguiu o link (A1) |
| Pasta das cópias, ou a pasta acima dela no projeto, por link para fora | `clone` recusado, saída 2 |
| Escritor mudando a irmã durante 200 passadas (mais de 25 mil escritas) | cópia e principal iguais em todas |

- `tests/test_forge_copia_unir_deps.py`: 49 testes, `OK`, na cópia de revisão.
- Suíte e mutação das três specs do diff: verdes no CI do commit revisado.

## Riscos aceitos e ferramentas
Nenhum risco aceito.

Não verificado aqui:
- **Irmã de outro dono e usuário que não é administrador:** as sondas rodaram com um usuário só. O programa não confere o dono da irmã; pela leitura, isso não muda conteúdo.
- **Instalação real da stack e medida de disco:** não refiz; a medida é da rodada colada no PR.
- **Outros sistemas de arquivos:** as sondas rodaram numa camada sobre xfs; btrfs não foi testado.

`gitleaks`, `semgrep` e `zizmor` não estão no PATH: lacuna registrada. O diff não toca workflow nem dependência.
